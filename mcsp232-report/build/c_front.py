import os, io, tempfile
from docx import Document as SrcDoc
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table
from PIL import Image
from docxlib import para_border

SYN = "/home/ubuntu/.cursor/projects/agent-repos-cur-poc-repo/uploads/MCSP-232_Synopsis_875c.docx"
TITLE = "Intelligent Resume Screening and Job Recommendation System"
SUB = "An NLP and Machine Learning Based Web Application"
STUDENT = "Vikrant"
ENROL = "2451259686"
GUIDE = "Nikhil Chavva"
YEAR = "2026"


SCANS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                     "redacted_scans" if os.environ.get("SCAN_SET") == "redacted" else "private_scans")


def scan(name):
    """Path of a scanned original, or None (the public build contains no scans)."""
    if os.environ.get("PRIVATE_SCANS") != "1" and os.environ.get("SCAN_SET") != "redacted":
        return None
    p = os.path.join(SCANS, name)
    return p if os.path.exists(p) else None


def scan_page(d, name, width_cm, caption=None):
    """Insert a scanned original, centred, optionally preceded by a bold caption line."""
    path = scan(name)
    if caption:
        d.p(caption, size=11, bold=True, space_after=4, align="left", keep_next=True)
    par = d.d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(0)
    par.add_run().add_picture(path, width=Cm(width_cm))


def cover(d):
    """Front page in the layout of Section XI (Sample Cover Page) of the IGNOU MCSP-232 guidelines."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docxlib import insert_ordered, SECTPR_ORDER
    sec = d.d.sections[0]
    pb = OxmlElement("w:pgBorders"); pb.set(qn("w:offsetFrom"), "page")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement("w:" + side)
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "12"); e.set(qn("w:space"), "24"); e.set(qn("w:color"), "000000")
        pb.append(e)
    insert_ordered(sec._sectPr, pb, SECTPR_ORDER)
    A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

    def centred(text, size, bold=True, after=6, before=0):
        p = d.p(text, align="center", size=size, bold=bold, space_after=after)
        p.paragraph_format.space_before = Pt(before)
        return p

    p = d.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(30); p.paragraph_format.space_after = Pt(46)
    p.add_run().add_picture(os.path.join(A, "ignou_wordmark.png"), width=Cm(13.5))
    centred("MCSP - 232", 14, after=18)
    centred(TITLE.upper(), 17, after=22)
    centred("by", 14, after=18)
    centred(STUDENT, 14, after=2)
    centred("Enrolment No: " + ENROL, 14, after=30)
    centred("Under Guidance", 14, after=2)
    centred("of", 14, after=2)
    centred(GUIDE, 14, after=36)
    centred("Submitted to the School of Computer and Information Sciences, IGNOU in partial fulfilment of the requirements for the award of the degree", 13, after=22)
    centred("Master of Computer Applications (MCA)", 16, after=22)
    centred(YEAR, 14, after=40)
    p = d.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(6)
    p.add_run().add_picture(os.path.join(A, "ignou_logo.png"), width=Cm(3.0))
    centred("Indira Gandhi National Open University", 16, after=2)
    centred("Maidan Garhi", 15, after=2)
    centred("New Delhi – 110068", 15, after=0)


# ------------------------------------------------------------------ Part A
def proforma_pages(d):
    d.front("Approved Project Proforma and Proposal Approval")
    if scan("proforma.jpg"):
        scan_page(d, "proforma.jpg", 14.6)
        d.d.add_page_break()
        scan_page(d, "approval_letter.jpg", 14.4, "Approval of the synopsis by the Regional Centre")
    else:
        d.p("The original Proforma for Approval of MCA Project Proposal (MCSP-232), signed by the student and the project guide and endorsed by the Regional Centre, together with the Regional Centre’s approval of the proposal, is bound on this page.", size=12)
        d.p("**Title of the project as approved:** " + TITLE, size=12)
        d.p("**Programme:** Master of Computer Applications (MCA_NEW)     **Course:** MCSP-232", size=12)
        d.spacer(40)
        d.p("[ Insert original approved proforma and approval letter ]", align="center", size=13, bold=True)
    d.front("Bio-data of the Project Guide")
    if scan("guide_cv.jpg"):
        scan_page(d, "guide_cv.jpg", 14.4)
        d.d.add_page_break()
        if scan("guide_id.jpg"):
            scan_page(d, "guide_id.jpg", 15.8, "Proof of identity of the project guide")
        else:
            d.p("Proof of identity of the project guide", size=11, bold=True)
            d.spacer(40)
            d.p("[ Insert certified copy of the guide’s proof of identity ]", align="center", size=13, bold=True)
    else:
        d.p("The bio-data of the project guide, bearing the guide’s signature and date, with a certified copy of the guide’s proof of identity, is bound on this page.", size=12)
        d.spacer(40)
        d.p("[ Insert signed bio-data of the project guide ]", align="center", size=13, bold=True)


def synopsis(d):
    d.front("Approved Project Synopsis (reproduced)")
    d.p("The text, tables and figures of the approved synopsis are reproduced on the following pages **without modification**, so that every section of this report can be traced to it. Where this report refines or corrects the synopsis, the change is declared in Appendix A. The original, signed synopsis must also be bound in the final submission (IGNOU rule VI.1(i)).", size=11)
    src = SrcDoc(SYN)
    rels = src.part.rels
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
    stylemap = {"Heading 1": "Syn H1", "Heading 2": "Syn H2", "Heading 3": "Syn H3"}
    tmp = tempfile.mkdtemp()
    first = True
    for el in src.element.body.iterchildren():
        if el.tag == W + "p":
            par = Paragraph(el, src)
            blips = el.findall(".//" + A + "blip")
            sty = par.style.name
            text = par.text.strip()
            for b in blips:
                rid = b.get(R + "embed")
                blob = rels[rid].target_part.blob
                path = os.path.join(tmp, rid + ".png")
                open(path, "wb").write(blob)
                w, h = Image.open(path).size
                width = min(15.0, 17.0 * w / h)
                p = d.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = True
                p.add_run().add_picture(path, width=Cm(width))
            if not text:
                continue
            if sty in stylemap:
                if first and False:
                    pass
                q = d.d.add_paragraph(style=stylemap[sty])
                d.runs(q, text)
            else:
                has_num = el.find(".//" + W + "numPr") is not None
                q = d.d.add_paragraph()
                q.paragraph_format.space_after = Pt(4)
                if text.startswith("Figure ") and ":" in text[:14]:
                    q.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    r = q.add_run(text); r.italic = True; r.font.size = Pt(10.5)
                    continue
                if has_num:
                    q.paragraph_format.left_indent = Cm(0.9)
                    q.paragraph_format.first_line_indent = Cm(-0.5)
                    text = "•  " + text
                r = q.add_run(text); r.font.size = Pt(11)
        elif el.tag == W + "tbl":
            t = Table(el, src)
            ncols = len(t.rows[0].cells)
            tb = d.d.add_table(rows=0, cols=ncols)
            tb.style = "Table Grid"
            tb.autofit = False
            colw = [16.0 / ncols] * ncols
            if ncols == 3: colw = [4.5, 5.5, 6.0]
            if ncols == 4: colw = [2.0, 6.0, 3.5, 4.5]
            for ri, row in enumerate(t.rows):
                cells = row.cells
                nr = tb.add_row()
                for ci in range(ncols):
                    c = nr.cells[ci]
                    pp = c.paragraphs[0]
                    pp.style = d.d.styles["Table Text"]
                    r = pp.add_run(cells[ci].text.strip())
                    r.font.size = Pt(9)
                    c.width = Cm(colw[ci])
                    if ri == 0:
                        r.bold = True
            d._grid(tb, colw)
            d.spacer(6)


# ------------------------------------------------------------------ Part B
def certificate(d):
    d.front("Certificate of Originality")
    if scan("certificate.jpg"):
        scan_page(d, "certificate.jpg", 14.0)
        return
    _certificate_form(d)


def _certificate_form(d):
    d.p("This is to certify that the project report titled **" + TITLE + "** submitted to Indira Gandhi National Open University in partial fulfilment of the requirement for the award of the degree of **MASTER OF COMPUTER APPLICATIONS**, is an authentic and original work carried out by Mr. " + STUDENT + " with Enrolment No. " + ENROL + " under my guidance.", size=12.5)
    d.p("The matter embodied in this project is genuine work done by the student and has not been submitted whether to this University or to any other University / Institute for the fulfilment of the requirements of any course of study.", size=12.5, space_after=30)
    t = d.d.add_table(rows=1, cols=2)
    t.autofit = False
    d._grid(t, [8.0, 8.0])
    c1, c2 = t.rows[0].cells
    c1.width = Cm(8.0); c2.width = Cm(8.0)
    dots = "……………………………………………"
    for c, lines in ((c1, ["", "………………………………", "(Signature of the Student)", "Date: …………………", "", "Name and Address of the student:", dots, dots, dots, "", "Enrolment No: " + ENROL]),
                     (c2, ["", "………………………………", "(Signature of the Guide)", "Date: …………………", "", "Name, Designation and Address of the Guide:", dots, dots, dots])):
        c.paragraphs[0].text = ""
        for i, ln in enumerate(lines):
            p = c.paragraphs[0] if i == 0 else c.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            d.runs(p, ln, size=11.5)


def acknowledgement(d):
    d.front("Acknowledgement")
    d.p("I express my sincere gratitude to my project guide, " + GUIDE + ", for the guidance, review and encouragement received during the preparation of this project proposal and report.", size=12)
    d.p("I thank the MCA Project Coordinator and the faculty of the School of Computer and Information Sciences, IGNOU, for the project guidelines that shaped the structure of this work, and the Regional Centre and Study Centre for their support.", size=12)
    d.p("I also acknowledge the open-source communities behind Python, Django, PostgreSQL, pgvector, spaCy, NLTK, scikit-learn and sentence-transformers, whose documentation and published research made this design possible, and my family and colleagues for their support.", size=12)
    d.p("" + STUDENT + "\nEnrolment No. " + ENROL, align="right", size=12)


def abstract(d):
    d.front("Abstract")
    d.p("Recruiters receive hundreds of resumes for a single vacancy, while job seekers search portals that rely on keyword filters. Manual screening is slow and inconsistent, and keyword matching misses candidates who describe the same skill in different words. This project, **" + TITLE + "**, proposes a role-based web application that automates both sides of the problem: it parses resumes with Natural Language Processing (NLP), scores every candidate–job pair with a transparent similarity model, ranks applicants for recruiters, and recommends relevant jobs to candidates.", size=11.5)
    d.p("The system is designed for three roles – Candidate, Recruiter and Administrator – and is organised in eight modules: user management and authentication, resume upload and parsing, job posting, the matching and screening engine, the job recommendation engine, application tracking, reports and dashboard, and administration. The design uses Python 3.12 with Django 5.x and Django REST Framework, PostgreSQL 16 with the pgvector extension, spaCy and NLTK for text processing, and scikit-learn and sentence-transformers for TF-IDF and 384-dimensional sentence embeddings. The approved composite score is **Match Score = 100 × (w_{1} × cosine_similarity(resume, job) + w_{2} × weighted_skill_overlap)** with w_{1} + w_{2} = 1; the report defines each input, the normalisation, the assumptions and the limitations of this score.", size=11.5)
    d.p("The report documents the analysis and design of the system: identification of need, feasibility, function-point sizing, Gantt and PERT/CPM schedules, a structured SRS, data flow diagrams (Levels 0–2), use-case, activity, sequence, state and class models, a normalised (3NF) database with constraints, the NLP and matching algorithms with complexity analysis, user-interface and API design, a security design with role-based access control, and a complete unit, integration and system test specification. It distinguishes the proposed design from what has been implemented and verified so far – the database scripts, which were executed on PostgreSQL 16, and reference source for core components, which was syntax-checked – and states that application-level test results and match-quality measurements are not included.", size=11.5)
    d.p("**Keywords:** resume parsing; natural language processing; TF-IDF; sentence embeddings; cosine similarity; weighted skill overlap; job recommendation; applicant screening; Django; PostgreSQL; pgvector.", size=11.5)


def contents(d):
    st = d.state
    pages = st.get("pages", {})
    d.front("Table of Contents")
    items = [(text, pages.get(text, "0")) for lvl, text in st.get("headings", [])]
    lv = [lvl for lvl, _ in st.get("headings", [])]
    d.toc_block('TOC \\o "1-3" \\u', items, lambda i: f"toc {lv[i]}" if lv else "toc 1")
    d.front("List of Figures")
    caps = st.get("caps", {})
    figs = [(full, caps.get(full, "0")) for label, full in st.get("figs", [])]
    d.toc_block('TOC \\h \\z \\t "Figure Caption,1"', figs, lambda i: "toc 3")
    d.front("List of Tables")
    tabs = [(full, caps.get(full, "0")) for label, full in st.get("tabs", [])]
    d.toc_block('TOC \\h \\z \\t "Table Caption,1"', tabs, lambda i: "toc 3")


ABBR = [
    ("3NF", "Third Normal Form"), ("AFP", "Adjusted Function Points"), ("ANN", "Approximate Nearest Neighbour"), ("API", "Application Programming Interface"),
    ("ATS", "Applicant Tracking System"), ("BERT", "Bidirectional Encoder Representations from Transformers"), ("BVA", "Boundary Value Analysis"),
    ("CPM", "Critical Path Method"), ("CRUD", "Create, Read, Update, Delete"), ("CSRF", "Cross-Site Request Forgery"), ("CSV", "Comma-Separated Values"),
    ("DDL", "Data Definition Language"), ("DFD", "Data Flow Diagram"), ("DRF", "Django REST Framework"), ("DPDP Act", "Digital Personal Data Protection Act, 2023 (India)"),
    ("ER / ERD", "Entity–Relationship (Diagram)"), ("FK", "Foreign Key"), ("FP / UFP", "Function Points / Unadjusted Function Points"), ("FR", "Functional Requirement"),
    ("GSC", "General System Characteristic"), ("HNSW", "Hierarchical Navigable Small World (graph index)"), ("HTTPS", "Hypertext Transfer Protocol Secure"),
    ("IEEE", "Institute of Electrical and Electronics Engineers"), ("IGNOU", "Indira Gandhi National Open University"), ("JSON", "JavaScript Object Notation"),
    ("MCA", "Master of Computer Applications"), ("ML", "Machine Learning"), ("MoSCoW", "Must / Should / Could / Won’t (prioritisation)"), ("NER", "Named Entity Recognition"),
    ("NFR", "Non-Functional Requirement"), ("NLP", "Natural Language Processing"), ("NLTK", "Natural Language Toolkit"), ("ORM", "Object–Relational Mapper"),
    ("PERT", "Program Evaluation and Review Technique"), ("PK", "Primary Key"), ("RBAC", "Role-Based Access Control"), ("RDBMS", "Relational Database Management System"),
    ("REST", "Representational State Transfer"), ("SBERT", "Sentence-BERT"), ("SDLC", "Software Development Life Cycle"), ("SQL", "Structured Query Language"),
    ("SRS", "Software Requirements Specification"), ("TF-IDF", "Term Frequency – Inverse Document Frequency"), ("TLS", "Transport Layer Security"),
    ("UC", "Use Case"), ("UI", "User Interface"), ("UML", "Unified Modeling Language"), ("UQ", "Unique constraint"), ("VAF", "Value Adjustment Factor"),
    ("WSGI", "Web Server Gateway Interface"), ("WSO", "Weighted Skill Overlap"), ("XSS", "Cross-Site Scripting"),
]


def abbreviations(d):
    d.front("List of Abbreviations")
    d.tbl(["Abbreviation", "Expansion"], [[a, b] for a, b in ABBR], [3.6, 12.4], None, "", size=10, zebra=True)
