"""Review documents: (1) substantive corrections, (2) items for guide confirmation, (3) IGNOU compliance checklist."""
import os, re, json, glob, subprocess, sys
import fitz
from docxlib import Doc

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "output")
sys.path.insert(0, HERE)
st = json.load(open(os.path.join(HERE, "state.json")))
TITLE = "Intelligent Resume Screening and Job Recommendation System"
def _n(s):
    return re.sub(r"\s+", " ", s).strip()


pdf = fitz.open(glob.glob(os.path.join(OUT, "MCSP232_Project_Report*.pdf"))[0])
n_pages = len(pdf)
labels = []
for _p in pdf:
    _m = re.findall(r"Page\s+(A-\d+|[ivxlcdm]+|\d+)\s*$", _p.get_text().strip(), flags=re.M)
    labels.append(_m[-1] if _m else None)
n_body = sum(1 for l in labels if l and l.isdigit())
n_roman = sum(1 for l in labels if l and re.fullmatch(r"[ivxlcdm]+", l))
_ch4 = int(st["pages"][[h for lvl, h in st["headings"] if _n(h).startswith("4 Coding")][0]])
_ch5 = int(st["pages"][[h for lvl, h in st["headings"] if _n(h).startswith("5 Testing")][0]])
n_ch4 = _ch5 - _ch4


def pg(prefix):
    """Printed page label of the first heading that starts with prefix."""
    for lvl, h in st["headings"]:
        if _n(h).startswith(_n(prefix)):
            lab = st["pages"][h]
            return ("p. " + lab) if lab else "?"
    raise SystemExit("heading not found: " + prefix)


def cap(prefix):
    for k, v in st["caps"].items():
        if k.startswith(prefix):
            return "p. " + v
    raise SystemExit("caption not found: " + prefix)


def tabno(key):
    return st["refs"]["tab:" + key]


ROMAN = {12: "xii", 13: "xiii", 14: "xiv", 15: "xv"}
OK, CONF, FIX = "{{ok:Satisfied}}", "{{pend:Requires confirmation}}", "{{test:Needs correction}}"


def new_doc(title, landscape=False):
    d = Doc(title)
    sec = d.d.sections[0]
    d._geom(sec, landscape)
    if landscape:
        d.TEXT_W_CM = 24.6
    d._fill_header(sec, True); d._fill_footer(sec, True, None)
    return d


def to_pdf(path):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUT, path], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)


# fidelity facts
import verify_fidelity
n_missing, ordered, n_title, bad_variants, obj_ok = verify_fidelity.run()
assert n_missing == 0 and ordered and not bad_variants and obj_ok

# ============================================================== 1. CORRECTIONS
d = new_doc("MCSP-232 revision: substantive corrections")
d.front("Substantive Corrections Made in This Revision")
d.p("Report: **" + TITLE + "** (MCSP-232, MCA_NEW). The revision keeps the report’s structure and all technically correct content; the cover page, proforma, approval letter, guide bio-data and Certificate of Originality were not touched. The approved synopsis reproduced in Part A is unchanged (all 417 text items were compared with the original and found verbatim and in order).", size=10.5, align="left")
sections = [
    ("A. Schedule (Sec. 2.3.4, 2.5, Appendix A S-1, S-8)", [
        "Measured the approved synopsis Gantt chart: A 0–2, B 2–4, C 3–4.5, D 4–7, E 6–9, F 8–10, G 9.5–11.5, H 11–13, I 12.5–14 weeks (ends at week 14). The synopsis PERT table has the same durations, but its predecessors read as finish-to-start total 17 weeks.",
        "The expanded report no longer adopts 17 weeks. The Gantt chart (about 14 weeks) is the schedule used and is redrawn from the synopsis data; 17 weeks appears only as the strict reading of the PERT table.",
        "Added the exact overlaps between dependent activities (" + tabno("overlap") + "): they net to 3.0 weeks along A–B–C–D–E–G–H–I, which accounts for 17 − 14.",
        "Effort, feasibility and risk text recomputed for 14 weeks (3.2 person-months; implied productivity 61.6 FP per person-month; about twelve weeks of contingency).",
        "Identified a second discrepancy: the synopsis says the critical path runs through the recommendation engine (F), but in its Gantt chart modules 6–7 (G) finish later (week 11.5 against week 10). Not decided by the report; left for the guide.",
    ]),
    ("B. Code and SQL (Chapter 4 and listings)", [
        "`experience.py`: a word such as “Marketing” before a year was read as the month March; month names are now matched as whole words.",
        "`parser.py`: DOCX text is now extracted in document order (the text said so; the code appended tables after paragraphs); ZIP file is closed after validation.",
        "`services.py`: a missing job now raises a defined `ApplicationError` instead of an unhandled `DoesNotExist`.",
        "`models_excerpt.py`: `employment_type` was an empty string in the model but NULL in the SQL schema; now consistent. Noted that `CheckConstraint(condition=…)` needs Django 5.1 or later.",
        "`recommend.py`: `hnsw.ef_search` now clamped to the pgvector maximum of 1000.",
        "`settings_security.py`: removed an incorrect claim that `DATA_UPLOAD_MAX_MEMORY_SIZE` limits resume files (it does not; Nginx and `validate_resume_file` do).",
        "`schema.sql` / `seed.sql`: skill names are now unique ignoring case (as the design and UC-18 state); the seed load skips case-only duplicates.",
        "All SQL scripts were re-run on PostgreSQL 16.16 with pgvector and the integrity probes repeated on the final schema; the Python fixes were re-run on sample inputs.",
        "Added " + tabno("listings") + ": for every listing, what was actually executed and what is only reference or framework-dependent source. No claim that the Django application exists or runs.",
    ]),
    ("C. Testing (Chapter 5, Appendix B)", [
        "Removed the “Actual result / Status” columns and empty result templates; Sec. 5.8 states that no test execution results are reported.",
        "Mapped every sub-requirement to test cases and found gaps: FR-2.1, 2.3, 3.2, 3.3, 3.6, 6.3, 7.5 and 11.6 had no test. Added eight test cases (TC-UNIT-M2-17…21, M4-15, M5-07, M7-07). Total is now 119 (79 unit, 12 integration, 28 system).",
        "Appendix B rebuilt at sub-requirement level; every one of the 51 FR sub-requirements and 13 NFRs is covered, and every test ID cited exists.",
    ]),
    ("D. Scope, assumptions and approved content", [
        "Appendix A refinements now carry a “Guide to confirm” column; added R-23 (consent and retention). Optical character recognition was moved from the out-of-scope list to an assumption (R-14), because the synopsis does not list it as out of scope.",
        "The 50:50 weights are described everywhere as an assumed, illustrative starting value; nothing says they are validated.",
        "Removed the Declaration by the Student: it is not required by the IGNOU guidelines.",
        "Fixed the experience formula in Appendix C; corrected the S-table so that the synopsis inconsistencies are stated neutrally.",
    ]),
    ("E. Originals supplied by the student (submission copy)", [
        "Inserted the scans of the signed proforma and approval letter (Part A), the guide’s CV and identity proof (Part A; the identity-proof scan was rotated upright), and the signed Certificate of Originality (front matter). The student ID card was not inserted because the guidelines do not require it.",
        "The scans contain personal data (including the guide’s Aadhaar number), so they were built into a separate copy that is not committed to the repository.",
        "The approval letter strikes out the “modifications recommended” option, which closes the open question about reformulation suggestions.",
    ]),
    ("F. Consistency and presentation", [
        "Re-checked every “Sec.” and Chapter cross-reference, figure and table reference, the contents (88 level 1–2 entries compared with the PDF), the lists of figures and tables, spelling, and pages with little content.",
        "Chapter 6: “dependency audit before submission” changed to “before release”.",
    ]),
]
for title, items in sections:
    d.h2(title) if False else d.p("**" + title + "**", size=11, align="left", keep_next=True)
    for it in items:
        d.bl([it], size=10)
p1 = os.path.join(OUT, "MCSP232_Revision_Corrections.docx"); d.save(p1); to_pdf(p1)

# ============================================================== 2. GUIDE CONFIRMATION
d = new_doc("MCSP-232 revision: points for guide confirmation")
d.front("Points Requiring the Project Guide’s Confirmation")
d.p("None of the following has been decided or treated as approved in the report. Each states the specific point and where it appears.", size=10.5, align="left")
rows = [
    ["1", "**Schedule overlaps.** The approved Gantt chart ends at week 14, but the synopsis PERT predecessors read strictly as finish-to-start give 17 weeks. Are the overlaps in " + tabno("overlap") + " (for example, database set-up starting one week before design ends) intended? If not, the schedule is 17 weeks.", "Sec. 2.5.3–2.5.4; App. A S-1"],
    ["2", "**Critical path.** The synopsis says the critical path runs through the recommendation engine (F); in its Gantt chart modules 6–7 (G) finish after F. Which is intended?", "Sec. 2.5.4; App. A S-8"],
    ["3", "**Module 8 in the plan.** Administration has no task in the synopsis PERT table or Gantt chart; the report assigns it to activities D and G.", "Sec. 2.5.1; R-4"],
    ["4", "**Schema additions** beyond the approved tables: `USER.is_active`, `JOB.embedding`, `SKILL.aliases`, `APPLICATION.semantic_score` and `skill_score`, tables `AUDIT_LOG` and `SYSTEM_CONFIG`, the composite foreign key (resume, candidate), and the two business-rule unique constraints.", "Sec. 3.4; R-1, 2, 3, 5, 7, 8, 11"],
    ["5", "**Status “interview”.** FR-9 lists it but the synopsis check constraint omits it; the report adds it.", "Sec. 3.4.3; R-6"],
    ["6", "**Assumed weights.** w₁ = w₂ = 0.5 is an assumed, illustrative starting value with no calibration. Confirm it may be used as the initial configuration.", "Sec. 3.5.8; R-17"],
    ["7", "**PDF library.** FR-11 requires PDF export; ReportLab is proposed but is not in the synopsis technology list.", "Sec. 3.6.7; R-10"],
    ["8", "**Django version.** Django 5.2 LTS is used (synopsis: “5.x”); newer 6.x releases exist and IGNOU asks for the latest versions.", "Sec. 1.7; R-13"],
    ["9", "**Text-based resumes only.** Scanned image-only resumes are rejected (no OCR). Confirm this assumption does not conflict with the approved scope.", "Sec. 1.5.3, 3.5.1; R-14"],
    ["10", "**Identity-stripped scoring text.** Names, contact details and demographic statements are removed before embedding. The synopsis lists bias checks only as future scope, so this is an added behaviour.", "Sec. 3.5.12; R-19"],
    ["11", "**Consent and retention.** A consent notice at registration and retention of 12 months (audit log 24 months) are proposed; the synopsis states no such policy.", "Sec. 6.7; R-23"],
    ["12", "**Proposed numeric targets.** NFR-1 to NFR-3 (≤ 5 s, ≤ 15 s, ≤ 3 s), the coverage target (80 %), and the evaluation sample size (at least 30 resumes and 5 jobs) are proposals, not approved figures.", "Sec. 2.6.5, 5.3, 5.7"],
    ["13", "**Function-point and productivity assumptions.** The estimate (197 function points; productivities 15, 25, 35 per person-month) is a design-time estimate and indicates that the 14-week plan is very ambitious.", "Sec. 2.5.2"],
    ["14", "**Software list on the proforma.** The proforma lists “Python, HTML, JavaScript, CSS3, Windows 11”; the synopsis and report use a wider stack (Django and DRF, PostgreSQL with pgvector, spaCy, NLTK, scikit-learn, sentence-transformers, Gunicorn and Nginx). Confirm that the Regional Centre treats the proforma entry as a summary and that no further action is needed.", "Part A, p. A-1; Sec. 1.7"],
]
d.tbl(["No.", "Point requiring confirmation", "Where in report"], rows, [1.0, 11.5, 3.5], None, "", size=9.2)
p2 = os.path.join(OUT, "MCSP232_Guide_Confirmation_Items.docx"); d.save(p2); to_pdf(p2)

# ============================================================== 3. COMPLIANCE CHECKLIST
d = new_doc("MCSP-232 final IGNOU compliance checklist", landscape=True)
d.front("Final IGNOU Compliance Checklist")
d.p("**Authority:** IGNOU, ~~Project Guidelines for MCA_NEW, MCSP-232 (July 2024 & January 2025)~~, Sections V–VII and XI. **Report:** " + TITLE + f" ({n_pages} PDF pages; page labels below are the printed labels). **Status key:** {OK} the requirement is met by the content actually in the report; {CONF} an input or decision outside the report is needed; {FIX} the requirement is not met and cannot be met by editing, because genuine evidence (software, test results, screen captures) does not exist.", size=10, align="left")
P = lambda s: pg(s)
rows = [
    # A. contents of the report (VI.1)
    ("A", "Report contents (Section VI.1)", None, None, None),
    ("A1", "Original approved proforma and project proposal; approval of the synopsis", "Part A: proforma A-1, approval letter A-2; synopsis from A-5", OK, "Scans of the originals are inserted in the submission copy (the copy in the repository carries marked blank pages instead, because the scans hold personal data). The approval letter (10/08/26) ticks “approved”. The reproduced synopsis is unchanged: all 417 text items match the original, in order."),
    ("A2", "Guide bio-data with signature and date; certified ID proof", "Part A: bio-data A-3, identity proof A-4", CONF, "The CV is signed and dated by the guide (15/12/2026). IGNOU asks for a certified copy of the identity proof; the scan is signed and dated by the guide (self-attested). Confirm that this is acceptable to the Regional Centre."),
    ("A3", "Certificate of Originality in the prescribed format", "Front matter, p. i", OK, "Signed and dated original inserted as a scan; title, name, enrolment number and dates agree with the report."),
    ("A4", "Project documentation, about 100–125 pages excluding coding", "Chapters 1–8, back matter", OK, f"Body is {n_body} printed pages; {n_body - n_ch4} excluding Chapter 4. Length only: completeness of evidence is assessed in B15–B24."),
    ("A5", "CD with executable files on the last page", "Last page, " + P("Compact Disc"), FIX, "No application exists, so no executable CD can be prepared; the page carries only the attachment marker."),
    # B. documentation topics (VI.2)
    ("B", "Documentation topics (Section VI.2) and assessment guidelines (Section VII)", None, None, None),
    ("B1", "Table of contents / index with page numbering", "Front matter", OK, "Real Word contents field; 88 level 1–2 entries compared with the PDF, no mismatch. Update fields in Word after final edits."),
    ("B2", "Introduction / objectives", P("1 Introduction"), OK, "Objectives O1–O9 are verbatim from the synopsis (checked by program)."),
    ("B3", "Identification of need", P("2.1"), OK, "Fact-finding limited to document analysis and literature review; stated as such."),
    ("B4", "Project planning and scheduling – PERT chart and Gantt chart", P("2.5.3") + ", " + P("2.5.4"), CONF, "Gantt follows the approved 14-week chart; PERT table read strictly gives 17 weeks. Guide to confirm the overlaps and the critical path (guide items 1–3)."),
    ("B5", "Cost and effort estimation (function points or similar)", P("2.5.2"), OK, "Function-point estimate with explicit assumptions; implied productivity for 14 weeks shown."),
    ("B6", "Software requirement specifications (standard structure)", P("2.6"), OK, "IEEE 830 / ISO 29148 structure; FR-1 to FR-11 preserved with sub-requirements; each traced to tests (Appendix B)."),
    ("B7", "Software-engineering paradigm applied", P("2.4"), OK, "Iterative and incremental, as in the synopsis."),
    ("B8", "Data models: DFD (levelled, with data dictionary), control-flow / state / sequence diagrams, ER with cardinality, class / use-case / activity diagrams", P("2.7") + ", " + P("2.8"), OK, "DFD 0/1/2 balanced; flow charts and activity diagram for control flow; 44-flow data dictionary."),
    ("B9", "Modularisation details", P("3.3") + ", " + P("3.6"), OK, "Eight modules, each with a specification."),
    ("B10", "Data integrity and constraints; database design; normalisation to 3NF", P("3.4"), CONF, "Documented and consistent with the executed SQL, but includes schema additions to the approved tables (guide items 4–5)."),
    ("B11", "Procedural / object-oriented design", P("3.5"), OK, "Pseudo-code, flow charts, complexity analysis; weights stated as assumed."),
    ("B12", "User-interface design; input and output design with validity checks", P("3.7") + ", " + P("3.8"), OK, "Wireframes are labelled as designs, not screenshots."),
    ("B13", "Test cases – unit and system", "pp. " + P("5.4")[3:] + "–" + P("5.6")[3:], OK, "119 specified cases with expected results; each requirement traced."),
    ("B14", "SQL for database and constraint creation", P("4.2"), OK, "Executed on PostgreSQL 16.16 with pgvector; probes repeated on the final schema."),
    ("B15", "SQL for data collection, cleaning, generation and insertion", P("4.2"), FIX, "Seed script and data plan only; the skill master and test data have not been compiled or generated."),
    ("B16", "SQL for access rights of different users", P("4.2") + ", " + P("6.6"), OK, "Roles and grants script executed (creation); effect of privileges not tested – stated in " + tabno("listings") + "."),
    ("B17", "Complete project coding with comments and descriptions", P("4.3"), FIX, "Only reference source for core components exists; the complete application does not."),
    ("B18", "Standardisation of coding, efficiency, error handling, parameter passing, validation", P("4.4"), OK, "Standards and conventions defined and illustrated in the listed code; they cannot yet be shown across a complete code base."),
    ("B19", "Testing techniques, strategies and plan", P("5.2") + ", " + P("5.3"), OK, "Specification of levels, techniques, plan, entry and exit criteria."),
    ("B20", "Test reports for unit and system test cases", P("5.8"), FIX, "No test has been executed; no results exist and none are reported."),
    ("B21", "Debugging and code improvement", P("5.8"), FIX, "Procedure only; there is no record of actual debugging."),
    ("B22", "System security measures: database / data security; user profiles and access rights (implementation)", P("6"), FIX, "Controls are specified as proposals; implementation and verification are not demonstrated."),
    ("B23", "Reports – sample layouts", P("7.2"), OK, "Templates; fields shown as ‹…›, not output."),
    ("B24", "Screen layouts / screen dumps", P("3.8") + ", " + P("7.4"), FIX, "Wireframes exist; screen dumps of a running system do not."),
    ("B25", "Future scope and further enhancement", P("8.2"), OK, "Synopsis items F1–F6 retained, others added."),
    ("B26", "Bibliography", "Bibliography, " + P("Bibliography"), CONF, "Entries compiled with care; arXiv, ACM, IGNOU, model-card and version references were checked online, the rest from knowledge. Student should re-verify before submission."),
    ("B27", "Appendices (if any); glossary", "App. A–D; Glossary", OK, "Appendices limited to refinements, traceability, formulas and test-data specification."),
    # C. format rules
    ("C", "Format and submission rules (Sections V and VI)", None, None, None),
    ("C1", "Single line spacing, A4, one side only", "Whole report", OK, "Single spacing, A4; print single-sided."),
    ("C2", "All pages, tables and figures numbered; tables and figures titled", "Whole report", OK, f"Pages A-n, i–{ROMAN[n_roman]}, 1–{n_body}; 30 figures and {len(st['tabs'])} tables captioned; lists generated; references resolve."),
    ("C3", "Project title identical throughout (VI.5, VI.10)", "Cover, headers, body", OK, f"{n_title} body occurrences, no variant found; in every page header."),
    ("C4", "Guide’s signature in certificate matches proforma (VI.5)", "Certificate; proforma", CONF, "Cannot be verified from scans; compare the two signatures yourself (the proforma signature is partly under the evaluator’s stamp)."),
    ("C5", "Latest versions of software (V, VIII)", P("1.7"), CONF, "Django 5.2 LTS used; 6.x exists (guide item 8)."),
    ("C6", "Project must include software development (III)", "–", FIX, "The application has not been developed."),
    ("C7", "Incorporate reformulation suggestions of the approval (II, V)", "App. A; Part A, p. A-2", OK, "The approval letter ticks approval only and strikes out the option of recommended modifications; the proforma’s reformulation box holds only an office annotation, no suggestion."),
    ("C8", "One bound original with CD; identical copy retained; posting instructions (VI.6–7)", "–", CONF, "Student action."),
    ("C9", "Student involved in every phase (VI.11)", "–", CONF, "Student’s responsibility; the report cannot attest to it."),
    # D. instructions on fidelity
    ("D", "Fidelity to the approved synopsis and no unsupported claims", None, None, None),
    ("D1", "Approved title, objectives O1–O9 and synopsis text preserved unchanged", "Cover; " + P("1.3") + "; Part A", OK, "Verified by program (417 items; title; objectives)."),
    ("D2", "Approved scope not materially changed", "App. A", CONF, "Refinements R-14, R-19 and R-23 add assumptions or behaviour; marked for guide confirmation."),
    ("D3", "Match-score formula unchanged; 50:50 weights stated as assumed", P("3.5.8"), OK, "Formula preserved; weights described as assumed and uncalibrated everywhere (R-17)."),
    ("D4", "Proposed design, implementation and verification kept distinct", P("1.9"), OK, tabno("evidence") + " and " + tabno("listings") + " state the position for each part."),
    ("D5", "No invented deployment, results, screenshots, datasets or measurements", "Whole report", OK, "Keyword scan of the full text reviewed; remaining hits are attributed literature figures, computed planning figures, or statements that evidence is absent."),
]
out = []
for r in rows:
    if r[2] is None:
        out.append(["**" + r[0] + "**", "**" + r[1] + "**", "", "", ""])
    else:
        out.append(list(r))
d.tbl(["No.", "Requirement", "Report section / page", "Status", "Remark"], out, [1.2, 7.2, 4.6, 3.2, 8.4], None, "", size=8.4)
cnt = {k: sum(1 for r in rows if r[3] == v) for k, v in (("Satisfied", OK), ("Requires confirmation", CONF), ("Needs correction", FIX))}
d.p(f"**Summary:** {cnt['Satisfied']} satisfied, {cnt['Requires confirmation']} require confirmation, {cnt['Needs correction']} need correction. Every “Needs correction” item depends on a working application, executed tests or captured screens, none of which exists; the report states this plainly instead of filling the gap.", size=10, align="left")
p3 = os.path.join(OUT, "MCSP232_IGNOU_Compliance_Checklist.docx"); d.save(p3); to_pdf(p3)
print("review documents built;", cnt)
