"""Companion documents: (1) compliance checklist, (2) remaining items & placeholder register."""
import os, re, json, collections, subprocess
import fitz
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn
from docx.shared import Cm
from docxlib import Doc

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "output")
BASE = "MCSP232_Project_Report_Intelligent_Resume_Screening_and_Job_Recommendation_System"
REPORT = os.path.join(OUT, BASE + ".docx"); REPORT_PDF = os.path.join(OUT, BASE + ".pdf")
st = json.load(open(os.path.join(HERE, "state.json")))
TITLE = "Intelligent Resume Screening and Job Recommendation System"

# ---------------------------------------------------------------- facts from the built report
pdf = fitz.open(REPORT_PDF)
labels, texts = [], []
for p in pdf:
    t = p.get_text(); texts.append(t)
    m = re.findall(r"Page\s+(A-\d+|[ivxlcdm]+|\d+)\s*$", t.strip(), flags=re.M)
    labels.append(m[-1] if m else "cover")
n_pages = len(pdf)
part_a = sum(1 for l in labels if l.startswith("A-")); front = sum(1 for l in labels if re.fullmatch(r"[ivxlcdm]+", l))
body = sum(1 for l in labels if l.isdigit())
ch4 = [h for lvl, h in st["headings"] if lvl == 1 and h.startswith("4 ")][0]
bodyheads = [(h, int(st["pages"][h])) for lvl, h in st["headings"] if lvl == 1 and st["pages"][h].isdigit()]
ch4_start = [p for h, p in bodyheads if h.startswith("4 ")][0]
ch5_start = [p for h, p in bodyheads if h.startswith("5 ")][0]
ch4_pages = ch5_start - ch4_start
body_excl_code = body - ch4_pages

# placeholders = yellow-highlighted runs
src = Document(REPORT)
ph = collections.OrderedDict()
cur_head = "Front matter"
def scan_par(par, head):
    for r in par.runs:
        if r._r.rPr is not None and r._r.rPr.find(qn("w:highlight")) is not None and r.text.strip():
            ph.setdefault(r.text.strip(), []).append(head)
for el in src.element.body.iterchildren():
    if el.tag.endswith("}p"):
        p = Paragraph(el, src)
        if p.style.name.startswith("Heading") or p.style.name == "Syn H1":
            cur_head = p.text.strip()[:60]
        scan_par(p, cur_head)
    elif el.tag.endswith("}tbl"):
        for row in Table(el, src).rows:
            seen = set()
            for c in row.cells:
                if id(c._tc) in seen: continue
                seen.add(id(c._tc))
                for p in c.paragraphs: scan_par(p, cur_head)

def first_page(token):
    for i, t in enumerate(texts):
        if token in t: return labels[i]
    return "–"

# objective check against the synopsis
import c_ch1
syn = Document("/home/ubuntu/.cursor/projects/agent-repos-cur-poc-repo/uploads/MCSP-232_Synopsis_875c.docx")
syn_text = "\n".join(p.text for p in syn.paragraphs)
obj_ok = all(o in syn_text for o in c_ch1.OBJ)
title_ok = TITLE in syn_text

# ---------------------------------------------------------------- helpers
def new_doc(title, landscape=True):
    d = Doc(title)
    d.TEXT_W_CM = 24.6
    sec = d.d.sections[0]
    d._geom(sec, landscape)
    d._fill_header(sec, True); d._fill_footer(sec, True, None)
    return d

def save_pdf(path):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUT, path], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)

D, P, T, H, N = "{{ok:Done}}", "{{pend:Pending – student}}", "{{test:Pending – evidence}}", "{{ph:Placeholder}}", "{{info:Note}}"
PI = "{{pend:Pending – implementation}}"; PG = "{{pend:Pending – guide}}"; PA = "{{ok:Partial}}"

# ================================================================ 1. COMPLIANCE CHECKLIST
d = new_doc("MCSP-232 compliance checklist")
d.front("MCSP-232 Compliance Checklist")
d.p("**Project:** " + TITLE + "     **Programme:** MCA_NEW     **Course:** MCSP-232", size=11, align="left")
d.p("**Authoritative sources:** (1) IGNOU, ~~Project Guidelines for MCA_NEW, MCSP-232 (July 2024 & January 2025)~~, downloaded from the IGNOU web site on 13 Dec 2026 (the file was not attached to the request, so the official PDF was retrieved from IGNOU’s assignment pages); (2) the approved synopsis supplied by the student. Section numbers below (I–XI, VI.1–VI.11) are those of the IGNOU guidelines.", size=10.5, align="left")
d.callout("test", "OVERALL STATUS.", f"The design-phase report is **complete**. The report **cannot yet satisfy IGNOU’s submission rules**, because IGNOU requires a completed, tested software project: the application is not implemented, no test has been executed, there are no screen dumps, no executable CD, and the proforma, guide bio-data, signatures and personal details are placeholders. Report size: {n_pages} PDF pages = 2 cover/notice + {part_a} (Part A: proposal) + {front} (front matter) + {body} (body, numbered 1–{body}); body pages excluding the coding chapter: **{body_excl_code}** (IGNOU: about 100–125 pages excluding coding).", size=10)
d.h2("A. Contents of the project report (Section VI.1)")
rows = [
    ["A1", "Original approved Proforma and Project Proposal (VI.1(i))", "Part A, pp. A-1 to A-16", H + " original must be bound in; approved synopsis reproduced verbatim", "Student: obtain/keep the signed original; insert"],
    ["A2", "Bio-data of the guide with signature and date (VI.1(ii)); certified ID proof (Sec. II item 2)", "Part A (template)", H, "Guide: complete and sign; attach certified ID copy"],
    ["A3", "Certificate of Originality in the prescribed format (VI.1(iii), X)", "Front matter, p. i", PA + " wording exactly as prescribed; signatures/addresses are placeholders", "Student and guide sign and date"],
    ["A4", "Project documentation (VI.1(iv))", "Chapters 1–8, back matter", PA + " analysis and design complete; implementation and test evidence pending", "See remaining-items document"],
    ["A5", "CD with executable files on the last page (VI.1(v))", "Last page (placeholder)", PI + " – cannot exist before the software", "Student: burn CD; keep identical copy for viva"],
]
d.tbl(["No.", "Requirement", "Where in report", "Status", "Action needed"], rows, [1.2, 7.4, 4.4, 6.4, 5.2], None, "", size=8.8)
d.h2("B. Required documentation topics (Section VI.2) and assessment guidelines (Section VII)")
rows = [
    ["B1", "Table of contents / index with page numbering", "Front matter", D + " (real Word TOC field; 90 level-1/2 entries cross-checked against the PDF)", "In Word: select all, press F9 after final edits"],
    ["B2", "Introduction / objectives", "Ch. 1", D + " nine approved objectives quoted verbatim", "–"],
    ["B3", "Identification of need", "Sec. 2.1", D, "Fact-finding rows marked “student to perform” are optional"],
    ["B4", "Project planning and scheduling – PERT chart **and** Gantt chart; cost and effort estimation by FPA", "Sec. 2.5", D + " (planned schedule; FPA = 197 AFP)", "Confirm 17-week baseline with guide"],
    ["B5", "Software Requirement Specification, preferably IEEE-standard", "Sec. 2.6", D + " IEEE 830 / ISO 29148 structure; FR-1.1 … FR-11.6, NFR-1 … NFR-13", "Guide review"],
    ["B6", "Software-engineering paradigm applied", "Sec. 2.4", D, "–"],
    ["B7", "Data models: DFD (levelled, with data dictionary), control flow, state / sequence diagrams, ER with cardinality, class / use-case / activity diagrams", "Sec. 2.7, 2.8", D + " DFD 0/1/2, use case, activity, 2 sequence, 2 state, 2 class, conceptual ER; 44-flow data dictionary", "–"],
    ["B8", "System design: modularisation, data integrity and constraints, database design, procedural / OO design", "Ch. 3", D, "Guide to confirm refinements (Appendix A, R-1 … R-22)"],
    ["B9", "Normalisation to at least 3NF; justify denormalisation", "Sec. 3.4.5", D, "–"],
    ["B10", "User-interface design; validation checks", "Sec. 3.7, 3.8", D + " as wireframes", "Real screens later"],
    ["B11", "Test cases – unit and system", "Sec. 5.4–5.6", D + " 123 designed cases; expected results derived from spec", "Execute and fill “Actual result”"],
    ["B12", "Coding – SQL for database / constraint creation", "Sec. 4.2", D + " executed once on PostgreSQL 16 + pgvector in the drafting environment", "Student re-runs on own machine"],
    ["B13", "Coding – SQL for data collection, cleaning, generation, insertion", "Sec. 4.2, App. D", PA + " seed script and data plan; actual data not created", "Prepare skill CSV and test data"],
    ["B14", "Coding – SQL access rights for different users", "Sec. 4.2, 6.6", D, "–"],
    ["B15", "Complete project coding with comments and descriptions", "Ch. 4", PI + " only design-stage reference code exists", "Write the application; add full listing"],
    ["B16", "Standardisation of coding, code efficiency, error handling, parameter passing, validation checks", "Sec. 4.4", D + " standards defined; " + PI + " not yet applied to real code", "Apply and show in code"],
    ["B17", "Testing techniques, strategies, plan", "Sec. 5.2, 5.3", D, "–"],
    ["B18", "Test reports for unit and system test cases", "Sec. 5.4–5.8", T, "Run tests; record results"],
    ["B19", "Debugging and code improvement", "Sec. 5.8", T + " procedure defined; no record exists", "Record real debugging actions"],
    ["B20", "System security measures: database / data security; user profiles and access rights", "Ch. 6", D + " as design; " + PI, "Implement; run TC-SEC-01 … 12"],
    ["B21", "Reports – sample layouts", "Ch. 7", D + " (placeholders only)", "Add real sample outputs"],
    ["B22", "Screen layouts / screen dumps in proper order", "Sec. 3.8, 7.5", PA + " wireframes done; " + T + " screen dumps", "Capture screenshots S02–S21"],
    ["B23", "Future scope and further enhancement", "Sec. 8.2", D, "–"],
    ["B24", "Bibliography (verifiable references)", "Bibliography", D + " 61 numbered references; web access dates only where opened", "Student re-verifies each entry"],
    ["B25", "Appendices; Glossary", "App. A–D; Glossary", D, "–"],
    ["B26", "Evaluation focus: analysis, design, coding, testing, security, reports, organisation of report (Sec. VII)", "All", PA, "Depends on implementation evidence"],
]
d.tbl(["No.", "Requirement", "Where in report", "Status", "Action needed"], rows, [1.2, 7.4, 3.2, 7.4, 5.4], None, "", size=8.6)
d.h2("C. Format and submission rules (Section VI.3–VI.11, V, II)")
rows = [
    ["C1", "Single line spacing, A4, printed one side only (VI.3)", "Whole report", D + " single spacing, A4; print single-sided", "Print"],
    ["C2", "All pages, tables and figures numbered; tables and figures titled (VI.3)", "Whole report", D + f" pages numbered (A-n, i–xiv, 1–{body}); 30 figures and 123 tables captioned; lists generated", "–"],
    ["C3", "Title identical to approved synopsis throughout (VI.5, VI.10)", "Cover, headers, certificate, declaration", D + " title string taken from the synopsis" if title_ok else T, "Do not change title"],
    ["C4", "Guide’s signature on the certificate matches the proforma (VI.5)", "Certificate", P, "Both signed by the same guide"],
    ["C5", f"Documentation about 100–125 pages excluding coding (VI.2)", "Chapters 1–8 + back matter", D + f" {body_excl_code} body pages excl. Ch. 4 (plus {front} front-matter pages); will grow with evidence", "Re-check after adding results/screens"],
    ["C6", "Only one bound original (not a photocopy) + CD; student keeps an identical copy (VI.6–VI.7)", "–", P, "Print two copies; bind one"],
    ["C7", "Posting: registered insured post; envelope marked “MCA PROJECT REPORT (MCSP-232)” to the Regional Director (VI.6–7)", "–", P, "Student"],
    ["C8", "Student involved in every phase; coding by the student (VI.11, IV)", "–", P + " (student responsibility)", "The student must understand, own and, where needed, rewrite this draft"],
    ["C9", "Incorporate reformulation suggestions from approval (II note iii; V)", "Appendix A", PG + " none known", "Read the approval letter and incorporate any suggestion"],
    ["C10", "Use latest software versions; no obsolete tools (V, VIII)", "Sec. 1.7, App. A R-13", PA + " Django 5.2 LTS retained; newer 6.x exists", "Guide to confirm"],
    ["C11", "Project must include software development; no theoretical projects (III)", "–", PI, "Develop the application"],
    ["C12", "At most one student per project; guide ≤ 5 IGNOU MCA students (VI.8, V)", "Part A", P, "Confirm; record on bio-data"],
    ["C13", "Genuine, original work; unfair-means rules (message; VII)", "Declaration", P, "Sign declaration only when true"],
    ["C14", "Viva-voce: carry report and identical CD; demonstrate; write code (VII)", "–", P, "Prepare demo"],
]
d.tbl(["No.", "Requirement", "Where / scope", "Status", "Action needed"], rows, [1.2, 8.0, 3.6, 6.4, 5.4], None, "", size=8.6)
d.h2("D. Fidelity to the approved synopsis")
rows = [
    ["D1", "Project title", "Identical, used verbatim (cover, header, certificate, declaration, abstract)", D if title_ok else T],
    ["D2", "Nine objectives O1–O9", "Quoted verbatim in Table 1.2" + (" (programmatically compared with the synopsis text)" if obj_ok else ""), D if obj_ok else T],
    ["D3", "Eight modules", "Sec. 3.6.1–3.6.8 with one specification each", D],
    ["D4", "Eleven entities (USER … RECOMMENDATION)", "All present in Figures 2.15, 3.3 and Sec. 3.4.3; two added (AUDIT_LOG, SYSTEM_CONFIG) – flagged", D],
    ["D5", "Technology stack", "Python 3.12, Django 5.x + DRF, HTML5/CSS3/Bootstrap 5/JS, PostgreSQL 16 + pgvector, spaCy, NLTK, scikit-learn, sentence-transformers, NumPy, pandas, pdfplumber/PyMuPDF, python-docx, Gunicorn, Nginx, Git/GitHub – all used; ReportLab added for PDF export (flagged)", D],
    ["D6", "Match-score formula and w₁ + w₂ = 1", "Preserved unchanged (Sec. 3.5.8, Table 3.19) with inputs, normalisation, assumptions, limitations", D],
    ["D7", "Differences between guidelines and synopsis, and inconsistencies inside the synopsis", "Appendix A, Tables A.1–A.3 (e.g. Gantt 14 weeks vs PERT 17 weeks; missing “interview” status; unbalanced DFD; Module 8 not scheduled)", D],
]
d.tbl(["No.", "Check", "Evidence", "Status"], rows, [1.2, 6.0, 14.2, 3.2], None, "", size=8.8)
d.h2("E. Verification performed on the deliverables")
rows = [
    ["Word and PDF contain the same content", "The PDF is produced from the DOCX by LibreOffice; 99.8 % of word tokens in the DOCX text were found in the PDF text (the rest are words split by line-end hyphenation)."],
    ["Table of contents and page numbering", "Page numbers were measured from the rendered PDF (headings by font size/weight, captions by text) and iterated to a fixed point; 90 TOC entries (levels 1–2) were cross-checked against the printed TOC with no mismatch."],
    ["Diagrams present and readable", "30 figures embedded (all listed in the List of Figures); every diagram page was inspected visually at print scale; large diagrams are on landscape pages; standalone copies are in the diagrams pack."],
    ["Tables", "123 tables, numbered by chapter, each with a caption and repeated header rows; widths fixed to the text block; each table page was reviewed visually."],
    ["Cross-references", "Every “Sec. x.y.z” and Chapter reference was checked against the heading list (all resolve); figure/table references resolve (no “??”)."],
    ["No unverified implementation or test claims", "A keyword scan (percentages, accuracy, passed, tested, deployed, screenshot, measured …) found 59 hits; each was reviewed: they are attributed literature figures, computed planning shares, or statements that evidence is absent."],
    ["Technical artefacts", "schema, seed, views and roles SQL executed on PostgreSQL 16.16 with pgvector (success; integrity rules probed); Nginx excerpt passed `nginx -t`; Python snippets compiled with Python 3.12; `scoring.py` and `experience.py` run once on sample inputs. These ran in the drafting environment only; the report asks the student to re-run them."],
    ["Not verified", "The DOCX was not opened in Microsoft Word (not available here); it was validated by python-docx and LibreOffice, and OOXML child ordering was made schema-conformant. Word’s pagination may differ slightly from the PDF: update fields in Word and re-export the PDF after final edits."],
]
d.tbl(["Check", "Result"], rows, [6.0, 18.6], None, "", size=8.8)
p1 = os.path.join(OUT, "MCSP232_Compliance_Checklist.docx"); d.save(p1); save_pdf(p1)

# ================================================================ 2. REMAINING ITEMS
d = new_doc("MCSP-232 remaining items")
d.front("Remaining Items Before Submission")
d.p("**Project:** " + TITLE + ". This list contains everything that this draft **cannot** supply and that must come from the student, the project guide, real implementation or real testing. Nothing in this list has been invented or pre-filled in the report.", size=10.5, align="left")
d.h2("1. Personal information and signatures (student)")
rows = [
    ["P1", "Full name, enrolment number, year of submission", "Cover; certificate; declaration; headers of Part A", "Replace every yellow placeholder"],
    ["P2", "Study Centre, Regional Centre, RC code, e-mail, mobile, postal address", "Part A (proforma summary); certificate; acknowledgement", "Copy from the approved proforma"],
    ["P3", "Original approved proforma (signed by student and guide, endorsed by evaluator) and proposal number / approval date", "Part A, pp. A-2/A-3", "Bind the original; fill the summary table"],
    ["P4", "Signature and date on the Certificate of Originality; address block", "Front matter, p. i", "Wet signature; must match guide’s signature on proforma"],
    ["P5", "Signature, place and date on the Declaration", "Front matter, p. ii", "Sign only when every statement is true"],
    ["P6", "Acknowledgement text (names)", "Front matter, p. iii", "Write personally"],
    ["P7", "Final conclusion written from real results", "Sec. 8.3", "Replace the placeholder paragraph"],
    ["P8", "Retention period, privacy contact, consent-form template, cost-rate assumption", "Ch. 6, Sec. 2.5.2, App. D", "Decide with the guide"],
    ["P9", "Observation / interview notes (optional fact-finding)", "Sec. 2.1", "Add only if actually performed"],
]
d.tbl(["No.", "Item", "Where in report", "Action"], rows, [1.2, 10.8, 7.0, 5.6], None, "", size=8.8)
d.h2("2. Project guide: details, approval and signatures")
rows = [
    ["G1", "Guide’s full details and biodata with signature and date; certified copy of identity proof", "Part A (template) – eligibility: Ph.D./M.Tech.(CS) ≥ 1 yr or B.E./B.Tech.(CS)/MCA/M.Sc.(CS) ≥ 2 yrs; ≤ 5 IGNOU MCA students"],
    ["G2", "Signature and date on the certificate (same as on the proforma)", "Front matter, p. i"],
    ["G3", "Review of the whole design; no approval is claimed or implied anywhere in the report", "All"],
    ["G4", "Confirm design refinements R-1 … R-22 (e.g. extra columns, two extra tables, PDF library, composite foreign key)", "Appendix A, Table A.2"],
    ["G5", "Confirm 17-week baseline instead of the synopsis’s 14 weeks; confirm Module 8 scheduling", "Appendix A, S-1, R-4"],
    ["G6", "Confirm the initial weights w₁ = w₂ = 0.5 as an uncalibrated starting point; agree evaluation dataset size and acceptance thresholds", "Sec. 3.5.8, 5.7"],
    ["G7", "Confirm Django 5.2 LTS versus the newest Django release", "Appendix A, R-13"],
    ["G8", "Confirm numeric performance targets NFR-1 … NFR-3 and the coverage target", "Sec. 2.6.5, 5.3"],
    ["G9", "Read the approval letter for reformulation suggestions and incorporate them", "Appendix A"],
]
d.tbl(["No.", "Item", "Where / reference"], rows, [1.2, 16.0, 7.4], None, "", size=8.8)
d.h2("3. Implementation (software development) – none of it has started")
rows = [
    ["I1", "Repository, virtual environment, PostgreSQL 16 + pgvector, migrations (including the raw-SQL composite foreign key)", "Activity C"],
    ["I2", "Module 1 – registration, login, RBAC, consent capture", "Activity D"],
    ["I3", "Module 2 – upload validation, extraction, cleaning, segmentation, entity / skill / experience extraction, embedding, persistence, review screen", "Activity D"],
    ["I4", "Module 3 – job CRUD with weighted skills, embedding, search", "Activity D"],
    ["I5", "Skill master data (CSV) and administration of skills / users", "Activity C–D, G"],
    ["I6", "Module 4 – embedding and TF-IDF backends, scoring functions, ranking, recomputation", "Activity E"],
    ["I7", "Module 5 – recommendation with pre-filter and cold start", "Activity F"],
    ["I8", "Module 6 – applications and status state machine with audit log", "Activity G"],
    ["I9", "Module 7 – reports, views, CSV / PDF export, dashboard", "Activity G"],
    ["I10", "Module 8 – weights configuration, audit viewer", "Activity G"],
    ["I11", "Security: settings, throttles, upload hardening, Nginx / Gunicorn / TLS, DB roles", "Activities G–H"],
    ["I12", "Complete source listing with comments (appendix) and **executable CD** for the last page (identical copy for viva)", "Activity I"],
]
d.tbl(["No.", "Item", "Plan reference"], rows, [1.2, 19.4, 4.0], None, "", size=8.8)
d.h2("4. Testing and evidence – none exists")
rows = [
    ["E1", "Execute the 71 unit, 12 integration, 28 system test cases; fill “Actual result” and “Status” (Tables 5.3 – 5.14); summary Table 5.16; defect log Table 5.17", "Ch. 5"],
    ["E2", "Match-quality experiment: build the labelled set, two raters, metrics, baselines B1–B4, choice of w₁", "Sec. 5.7"],
    ["E3", "Parsing accuracy on labelled synthetic / consented resumes", "Sec. 5.7"],
    ["E4", "Timings for NFR-1 … NFR-3 (median and 95th percentile, reference machine described)", "Sec. 5.6"],
    ["E5", "Screen dumps S02 … S21 in order; sample output files R1 – R5", "Sec. 7.5"],
    ["E6", "Debugging and code-improvement record with before / after evidence", "Sec. 5.8"],
    ["E7", "Recount of function points from the finished system; planned-versus-actual schedule (optional)", "Sec. 2.5"],
    ["E8", "Re-run the SQL scripts and the other drafting-environment checks on your own machine and confirm the statement in Sec. 4", "Ch. 4"],
]
d.tbl(["No.", "Item", "Report location"], rows, [1.2, 19.4, 4.0], None, "", size=8.8)
d.h2("5. Finalising the document")
for s in [
    "Replace each placeholder (register below) and change the status tags ({{ok:DESIGN COMPLETE}}, {{pend:IMPLEMENTATION PENDING}}, {{test:TESTING PENDING}}) to reflect reality; delete the “Document Status Notice” page.",
    "Update the Abstract, Chapter 1 status line and Sec. 8.3 to describe the finished work; remove statements that say “not implemented”.",
    "Re-verify every bibliography entry; remove any reference you did not actually use.",
    "In Word: select all, press F9 (update fields) so that the TOC, List of Figures and List of Tables page numbers match Word’s own pagination; export the final PDF from Word; check for blank or half-empty pages around the landscape diagrams.",
    "Check the page count of the documentation (100–125 pages excluding coding), print single-sided on A4, bind one original with the CD on the last page, keep an identical copy.",
]:
    d.bl([s], size=10.5)
d.h2("6. Placeholder register (extracted from the report)")
d.p(f"{len(ph)} distinct placeholders occur in the report ({sum(len(v) for v in ph.values())} occurrences). First page is the printed page label.", size=10.5, align="left")
rows = []
for tok, heads in ph.items():
    rows.append(["[" + tok.strip("[]") + "]" if not tok.startswith("[") else tok, str(len(heads)), first_page(tok), "; ".join(sorted(set(heads)))[:90]])
d.tbl(["Placeholder", "Count", "First page", "Section(s)"], rows, [8.4, 1.6, 2.2, 12.4], None, "", size=8.4)
p2 = os.path.join(OUT, "MCSP232_Remaining_Items_and_Placeholders.docx"); d.save(p2); save_pdf(p2)
print("ok", len(ph), "placeholders")
