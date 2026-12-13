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
STUDENT = "[[STUDENT FULL NAME]]"
ENROL = "[[ENROLMENT NO.]]"
GUIDE = "[[PROJECT GUIDE FULL NAME]]"
YEAR = "[[YEAR OF SUBMISSION]]"


def cover(d):
    d.p("MCSP – 232", align="center", size=16, bold=True, space_after=26)
    d.p(TITLE.upper(), align="center", size=24, bold=True, color=__import__("docx").shared.RGBColor(0x1F, 0x38, 0x64), space_after=8)
    d.p(SUB, align="center", size=15, italic=True, space_after=34)
    d.p("by", align="center", size=13, space_after=14)
    d.p(STUDENT, align="center", size=15, bold=True, space_after=2)
    d.p("Enrolment No: " + ENROL, align="center", size=13, space_after=26)
    d.p("Under Guidance of", align="center", size=13, space_after=14)
    d.p(GUIDE, align="center", size=15, bold=True, space_after=34)
    d.p("Submitted to the School of Computer and Information Sciences, IGNOU in partial fulfilment of the requirements for the award of the degree", align="center", size=12.5, space_after=16)
    d.p("Master of Computer Applications (MCA)", align="center", size=17, bold=True, space_after=8)
    d.p("Programme Code: MCA_NEW", align="center", size=12, space_after=24)
    d.p(YEAR, align="center", size=14, bold=True, space_after=26)
    d.p("Indira Gandhi National Open University", align="center", size=15, bold=True, space_after=2)
    d.p("Maidan Garhi, New Delhi – 110068", align="center", size=13, space_after=0)


def notice(d):
    d.d.add_page_break()
    d.p("DOCUMENT STATUS NOTICE", align="center", size=14, bold=True, space_after=2)
    d.p("(Remove this page before final submission)", align="center", size=10.5, italic=True, space_after=8)
    d.p("This report was prepared from (a) the approved synopsis for **" + TITLE + "** and (b) the official IGNOU ~~Project Guidelines for MCA_NEW (MCSP-232)~~. It is, at present, a **design-phase report**. It must not be read, or submitted, as evidence that the system has been built or tested.", size=11)
    d.tbl(["Area", "Status in this document", "What is still required"], [
        ["Analysis, SRS, DFD/ER/UML models, planning (Gantt, PERT, FPA)", "{{ok:Complete}} derived from the synopsis", "Review and approval by the project guide."],
        ["System, database, algorithm and UI design; security design", "{{ok:Complete}} as a design", "Guide review; confirmation of the design refinements listed in Appendix A."],
        ["Source code, SQL scripts, executable files, CD", "{{pend:Not started}}", "Actual development by the student; code listings; executable CD for the last page."],
        ["Unit, integration and system test **results**", "{{test:Not performed}} (test **design** is complete)", "Execute the test cases; record actual results; debugging log."],
        ["Screenshots / screen dumps", "{{test:Not available}} (wireframes only)", "Capture from the working application."],
        ["Match-quality and performance measurements", "{{test:Not measured}}; no figures are quoted", "Run the evaluation protocol in Chapter 5."],
        ["Signatures, proforma, guide bio-data, certificate, declaration", "{{ph:Placeholders}} only", "Student and guide personal details and original signatures."],
    ], [5.6, 4.9, 5.5], None, "", size=9.5, zebra=False)
    d.p("**Status tags used throughout the report:**  {{ok:DESIGN COMPLETE}} the design or analysis is finished;  {{pend:IMPLEMENTATION PENDING}} code has not been written;  {{test:TESTING PENDING}} no test has been run and no result exists;  {{ph:PLACEHOLDER}} personal information, signatures or evidence that only the student or guide can supply (highlighted in yellow, shown in square brackets).", size=10.5)
    d.p("IGNOU’s guidelines require the final report to describe a **completed** software project (implemented, tested, with screen dumps, test reports, an executable CD and signed documents). The student must complete the pending items, replace every placeholder and update the status tags before the report is bound and submitted.", size=10.5)


# ------------------------------------------------------------------ Part A
def proforma_pages(d):
    d.front("Approved Project Proforma and Proposal")
    d.callout("ph", "PLACEHOLDER – ORIGINAL DOCUMENT REQUIRED.", "IGNOU rule VI.1(i): the project report must contain the **original copy** of the approved Proforma and Project Proposal. Bind the original, signed and Regional-Centre-endorsed proforma on the next page. It cannot be generated or reproduced by this document.")
    d.p("The table below records the entries of the ~~Proforma for Approval of MCA Project Proposal (MCSP-232)~~ so that the information in this report can be cross-checked against the original. Items that depend on the student or the guide are placeholders.", size=11)
    d.kv([
        ("Enrolment No.", ENROL), ("Study Centre / Regional Centre / RC Code", "[[STUDY CENTRE]] / [[REGIONAL CENTRE]] / [[RC CODE]]"),
        ("E-mail / Mobile No.", "[[E-MAIL]] / [[MOBILE]]"), ("Name and address of the student", "[[NAME AND POSTAL ADDRESS]]"),
        ("Title of the project (identical throughout)", "**" + TITLE + "**"),
        ("Name and address of the guide", "[[GUIDE NAME, DESIGNATION, ORGANISATION, ADDRESS]]"),
        ("Educational qualification of the guide", "[[Ph.D. / M.Tech. / B.E. / B.Tech. / MCA / M.Sc. in Computer Science / IT]]"),
        ("Working / teaching experience of the guide", "[[YEARS AND ORGANISATIONS]]"),
        ("Software used in the project", "Python 3.12; Django 5.x and Django REST Framework; HTML5, CSS3, Bootstrap 5, JavaScript; PostgreSQL 16 with pgvector; spaCy, NLTK, scikit-learn, sentence-transformers, NumPy, pandas; pdfplumber / PyMuPDF, python-docx; Gunicorn and Nginx; Git and GitHub"),
        ("Is this the first submission?", "[[YES / NO]]"), ("Project proposal number (office use)", "[[ASSIGNED BY REGIONAL CENTRE]]"),
        ("Approval status and date (office use)", "[[APPROVED / NOT APPROVED, DATE, EVALUATOR SIGNATURE]]"),
        ("Suggestions for reformulation (if any)", "[[COPY FROM APPROVAL LETTER – must be incorporated per IGNOU Section II note (iii)]]"),
    ], widths=(5.4, 10.6), size=10)
    d.pagebreak()
    d.p("[ Place the original approved proforma here ]", align="center", size=13, bold=True, color=None)
    d.pagebreak()
    d.front("Bio-data of the Project Guide")
    d.callout("ph", "PLACEHOLDER – TO BE COMPLETED AND SIGNED BY THE GUIDE.", "IGNOU rule VI.1(ii): the report must contain the bio-data of the guide with her/his **signature and date** (a certified copy of the guide’s identity proof is also required with the proposal). The guide’s signature must match the signature on the proforma and on the Certificate of Originality.")
    d.kv([
        ("Full name", "[[GUIDE FULL NAME]]"), ("Present designation and organisation", "[[DESIGNATION, ORGANISATION]]"),
        ("Official address, telephone, e-mail", "[[ADDRESS / PHONE / E-MAIL]]"),
        ("Highest qualification (Computer Science / IT)", "[[DEGREE, SPECIALISATION, INSTITUTION, YEAR]]"),
        ("Other qualifications", "[[IF ANY]]"),
        ("Total experience (software development / teaching)", "[[YEARS]]  (eligibility: Ph.D./M.Tech. in CS with ≥ 1 year; or B.E./B.Tech.(CS)/MCA/M.Sc.(CS) with ≥ 2 years)"),
        ("Areas of expertise", "[[AREAS]]"),
        ("Number of IGNOU MCA students currently guided", "[[N]]  (must not exceed 5 at any time)"),
        ("Signature of the guide", "[[SIGNATURE]]"), ("Date", "[[DATE]]"),
    ], widths=(6.0, 10.0), size=10.5)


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
    d.p("This is to certify that the project report titled **" + TITLE + "** submitted to Indira Gandhi National Open University in partial fulfilment of the requirement for the award of the degree of **MASTER OF COMPUTER APPLICATIONS**, is an authentic and original work carried out by Mr. / Ms. " + STUDENT + " with Enrolment No. " + ENROL + " under my guidance.", size=12.5)
    d.p("The matter embodied in this project is genuine work done by the student and has not been submitted whether to this University or to any other University / Institute for the fulfilment of the requirements of any course of study.", size=12.5, space_after=30)
    t = d.d.add_table(rows=1, cols=2)
    t.autofit = False
    d._grid(t, [8.0, 8.0])
    c1, c2 = t.rows[0].cells
    c1.width = Cm(8.0); c2.width = Cm(8.0)
    for c, lines in ((c1, ["", "………………………………", "(Signature of the Student)", "Date: …………………", "", "Name and Address of the student:", "[[STUDENT NAME]]", "[[STUDENT ADDRESS]]", "", "Enrolment No: " + ENROL]),
                     (c2, ["", "………………………………", "(Signature of the Guide)", "Date: …………………", "", "Name, Designation and Address of the Guide:", "[[GUIDE NAME]]", "[[DESIGNATION]]", "[[ADDRESS]]", ""])):
        c.paragraphs[0].text = ""
        for i, ln in enumerate(lines):
            p = c.paragraphs[0] if i == 0 else c.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            d.runs(p, ln, size=11.5)
    d.spacer(10)
    d.callout("ph", "PLACEHOLDER – SIGNATURES.", "This page follows the format prescribed in Section X of the IGNOU guidelines. It is intentionally unsigned. The student and the guide must sign and date it personally, and the guide’s signature must match the one on the approved proforma.")


def declaration(d):
    d.front("Declaration by the Student")
    d.p("I, " + STUDENT + ", Enrolment No. " + ENROL + ", a student of the Master of Computer Applications (MCA_NEW) programme of Indira Gandhi National Open University, hereby declare that:", size=12)
    d.nl([
        "the project report titled **" + TITLE + "** is my own work, carried out under the guidance of " + GUIDE + ";",
        "I took part in every phase of the project – requirement analysis, design, coding, testing and documentation;",
        "all source code, test cases, test results, screen dumps and measurements presented in this report were produced by me from the system actually developed; no result has been copied, estimated or invented;",
        "all books, papers, software libraries, datasets and web resources that I have used are acknowledged in the Bibliography, and any third-party code or data is identified in the report;",
        "any personal data used for testing was either synthetic or collected with the consent of the data subjects; and",
        "this report has not been submitted, in whole or in part, to this or any other University or Institute for any other course or award.",
    ], size=12, fmt="({})")
    d.spacer(14)
    d.p("Place: [[PLACE]]                                                                     Signature: [[SIGNATURE]]", size=12, align="left")
    d.p("Date: [[DATE]]                                                                       Name: " + STUDENT, size=12, align="left")
    d.callout("ph", "STUDENT ACTION REQUIRED.", "Clause (3) can truthfully be signed only after the implementation and testing are finished. Do not sign this declaration while the status tags in the report still show implementation or testing as pending.")


def acknowledgement(d):
    d.front("Acknowledgement")
    d.callout("ph", "PLACEHOLDER – PERSONAL TEXT.", "An acknowledgement is a personal statement. The skeleton below names only roles; replace every bracketed item with real names, or delete a paragraph that does not apply.")
    d.p("I express my sincere gratitude to my project guide, " + GUIDE + ", [[DESIGNATION, ORGANISATION]], for the guidance, review and encouragement received during the preparation of this project proposal and report.", size=12)
    d.p("I thank the MCA Project Coordinator and the faculty of the School of Computer and Information Sciences, IGNOU, for the project guidelines that shaped the structure of this work, and the Regional Centre [[REGIONAL CENTRE]] and Study Centre [[STUDY CENTRE]] for their support.", size=12)
    d.p("I also acknowledge the open-source communities behind Python, Django, PostgreSQL, pgvector, spaCy, NLTK, scikit-learn and sentence-transformers, whose documentation and published research made this design possible, and my family and colleagues [[NAMES, IF ANY]] for their support.", size=12)
    d.p("[[STUDENT FULL NAME]]\nEnrolment No. [[ENROLMENT NO.]]", align="right", size=12)


def abstract(d):
    d.front("Abstract")
    d.p("Recruiters receive hundreds of resumes for a single vacancy, while job seekers search portals that rely on keyword filters. Manual screening is slow and inconsistent, and keyword matching misses candidates who describe the same skill in different words. This project, **" + TITLE + "**, proposes a role-based web application that automates both sides of the problem: it parses resumes with Natural Language Processing (NLP), scores every candidate–job pair with a transparent similarity model, ranks applicants for recruiters, and recommends relevant jobs to candidates.", size=11.5)
    d.p("The system is designed for three roles – Candidate, Recruiter and Administrator – and is organised in eight modules: user management and authentication, resume upload and parsing, job posting, the matching and screening engine, the job recommendation engine, application tracking, reports and dashboard, and administration. The design uses Python 3.12 with Django 5.x and Django REST Framework, PostgreSQL 16 with the pgvector extension, spaCy and NLTK for text processing, and scikit-learn and sentence-transformers for TF-IDF and 384-dimensional sentence embeddings. The approved composite score is **Match Score = 100 × (w_{1} × cosine_similarity(resume, job) + w_{2} × weighted_skill_overlap)** with w_{1} + w_{2} = 1; the report defines each input, the normalisation, the assumptions and the limitations of this score.", size=11.5)
    d.p("This report documents the complete analysis and design of the system: identification of need, feasibility, function-point sizing, Gantt and PERT/CPM schedules, a structured SRS, DFDs (Levels 0–2), use-case, activity, sequence, state and class models, a normalised (3NF) database with constraints, the NLP and matching algorithms with complexity analysis, user-interface and API design, a security design with role-based access control, and a complete unit, integration and system test design.", size=11.5)
    d.callout("pend", "STATUS OF THE WORK.", "At the time of writing, the application has **not** been implemented and **no test has been executed**. Accordingly, this report contains no screenshots, test results, accuracy figures or performance measurements; the sections that require such evidence are marked as pending and will be completed from the working system.", size=10.5)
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
