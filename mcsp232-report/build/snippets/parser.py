"""resumes/parser.py - text extraction and validation for PDF / DOCX resumes."""
from __future__ import annotations

import re
import unicodedata
import zipfile
from pathlib import Path

MIN_CHARS = 100


class ResumeError(Exception):
    """Base class for resume validation / parsing problems shown to the user."""


class NoTextError(ResumeError):
    """The document has no extractable text (for example, a scanned image)."""


def validate_resume_file(path: Path, max_bytes: int) -> None:
    """Raise ResumeError unless path is a PDF/DOCX of acceptable size and signature."""
    suffix = path.suffix.lower()
    if suffix not in {".pdf", ".docx"}:
        raise ResumeError("Only PDF or DOCX files are accepted.")
    if path.stat().st_size > max_bytes:
        raise ResumeError("The file is larger than the allowed size.")
    with path.open("rb") as fh:
        head = fh.read(8)
    if suffix == ".pdf" and not head.startswith(b"%PDF-"):
        raise ResumeError("The file is not a valid PDF.")
    if suffix == ".docx":
        if not zipfile.is_zipfile(path):
            raise ResumeError("The file is not a valid DOCX document.")
        with zipfile.ZipFile(path) as archive:
            if "word/document.xml" not in archive.namelist():
                raise ResumeError("The file is not a valid DOCX document.")


def _pdf_text_pdfplumber(path: Path) -> str:
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        return "\n".join((page.extract_text() or "") for page in pdf.pages)


def _pdf_text_pymupdf(path: Path) -> str:
    import fitz  # PyMuPDF
    with fitz.open(path) as doc:
        return "\n".join(page.get_text() for page in doc)


def _docx_text(path: Path) -> str:
    """Paragraphs and table cells of a DOCX file, in document order."""
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    doc = Document(str(path))
    parts: list[str] = []
    for child in doc.element.body.iterchildren():
        if child.tag.endswith("}p"):
            parts.append(Paragraph(child, doc).text)
        elif child.tag.endswith("}tbl"):
            for row in Table(child, doc).rows:
                parts.extend(cell.text for cell in row.cells)
    return "\n".join(parts)


def clean_text(text: str) -> str:
    """Unicode NFKC, bullet and hyphenation repair, whitespace collapse (keeps lines)."""
    text = unicodedata.normalize("NFKC", text).replace("\u00a0", " ")
    text = re.sub(r"[\u2022\u25aa\u25cf\uf0b7]", "- ", text)
    text = re.sub(r"(\w)-\n([a-z])", r"\1\2", text)
    text = re.sub(r"[^\S\n]+", " ", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def extract_text(path: Path) -> str:
    """Return cleaned plain text of a text-based PDF or DOCX; raise NoTextError if empty."""
    if path.suffix.lower() == ".pdf":
        text = _pdf_text_pdfplumber(path)
        if len(text.strip()) < MIN_CHARS:
            text = _pdf_text_pymupdf(path)
    else:
        text = _docx_text(path)
    if len(text.strip()) < MIN_CHARS:
        raise NoTextError("No extractable text; please upload a text-based file.")
    return clean_text(text)
