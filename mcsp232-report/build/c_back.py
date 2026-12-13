from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from c_refs import REFS


def bibliography(d):
    d.front("Bibliography")
    d.p("References are numbered in order of first citation in the text (IEEE style). Web resources carry an access date only where the page was actually opened while preparing this report. The student should re-verify each entry (author names, pages, URLs) against the original source before submission.", size=10.5, italic=True)
    for i, key in enumerate(d.cites, 1):
        par = d.d.add_paragraph()
        par.paragraph_format.left_indent = Cm(1.1)
        par.paragraph_format.first_line_indent = Cm(-1.1)
        par.paragraph_format.space_after = Pt(4)
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        d.runs(par, f"[{i}]\t" + REFS[key], size=10.5)
        par.paragraph_format.tab_stops.add_tab_stop(Cm(1.1))


def appendix_a(d):
    d.chapter("Refinements, Clarifications and Traceability to the Approved Synopsis", label="A")
    d.p("This appendix lists every place where this report goes beyond, clarifies or differs from the approved synopsis or the IGNOU guidelines, so that the guide can confirm each decision. Nothing in the approved title, objectives, modules, entities or scoring formula has been changed.")
    d.h2("Requirements of the IGNOU guidelines not covered in the synopsis")
    d.tbl(["ID", "IGNOU requirement {cite:ignou}", "Synopsis", "Handling in this report"], [
        ["G-1", "Cost and effort estimation by function points or similar (Sec. VII)", "Absent", "Added: function-point analysis, effort scenarios, Sec. 2.5.2"],
        ["G-2", "Software-engineering paradigm applied (Sec. VI.2)", "One paragraph (9.10)", "Justified against alternatives, Sec. 2.4"],
        ["G-3", "Data dictionary for entities, relationships and data flows", "Absent", "Sec. 2.8 (stores, entities, 44 flows) and Sec. 3.4.3 (attributes)"],
        ["G-4", "State, sequence, activity, class diagrams where relevant", "DFD, use case, architecture, ER only", "Added in Sec. 2.7"],
        ["G-5", "SRS using a recognised standard", "FR / NFR lists", "IEEE 830 / ISO 29148 structure, Sec. 2.6"],
        ["G-6", "Procedural design as flow chart / pseudo-code", "Formula only", "Sec. 3.5"],
        ["G-7", "SQL for creation, data loading, access rights; views", "Absent", "Sec. 4.2; roles and views in Ch. 6"],
        ["G-8", "Unit and system test cases, test reports, debugging record", "Absent", "Ch. 5 (design); reports {{test:pending}}"],
        ["G-9", "Sample reports and screen dumps", "Report list only", "Ch. 7 (layouts); screen dumps {{test:pending}}"],
        ["G-10", "Use the latest versions of software packages", "Django 5.x", "See R-13"],
        ["G-11", "Documentation of about 100–125 pages excluding code", "–", "Status given in the compliance checklist"],
        ["G-12", "Original proforma, signed guide bio-data, signed certificate, CD of executables", "–", "Placeholders (Part A, front matter, last page)"],
        ["G-13", "ER diagram with attributes, entities, relationships and cardinality; DFDs levelled with proper inputs/outputs", "ER without attributes; unbalanced DFD", "{fig:er_chen}, {fig:er_physical}, {fig:dfd1}"],
        ["G-14", "Normalise to at least 3NF; explain denormalisation", "Claimed 3NF", "Dependencies and deliberate denormalisations, Sec. 3.4.5"],
        ["G-15", "Software list of Sec. VIII; other latest tools allowed", "Python, Django, PostgreSQL, etc.", "PostgreSQL and the ML libraries are not in the Sec. VIII list but note (iii) permits current technologies."],
    ], [1.1, 5.9, 3.6, 5.4], "gaps", "IGNOU requirements not covered by the synopsis", size=8.8)
    d.h2("Design refinements and additions")
    d.tbl(["ID", "Refinement", "Reason", "Report"], [
        ["R-1", "Column `is_active` in USER", "Administrator must deactivate accounts (FR-10.2).", "3.4.3"],
        ["R-2", "Column `embedding VECTOR(384)` in JOB", "Cosine similarity needs the job vector; stored to avoid recomputation.", "3.4.3"],
        ["R-3", "Column `aliases TEXT[]` in SKILL", "Synonym handling promised in Section 5.2 of the synopsis (“ML” vs “machine learning”).", "3.4.3, 3.5.7"],
        ["R-4", "Module 8 scheduled inside activities D and G", "The PERT table has no task for Module 8; the skill master is needed before parsing.", "2.5.1"],
        ["R-5", "Columns `semantic_score`, `skill_score` in APPLICATION", "Explainable score; skill-gap report.", "3.4.3"],
        ["R-6", "Status value `interview` in APPLICATION", "FR-9 lists it; the synopsis CHECK constraint did not.", "3.4.3, 2.7.7"],
        ["R-7", "Tables AUDIT_LOG and SYSTEM_CONFIG", "Module 8 requires audit logs and configurable weights.", "3.4.3"],
        ["R-8", "Constraints: UNIQUE on profile user ids, (job, candidate), (candidate, job); CHECKs; ON DELETE rules", "Synopsis marked keys but left constraints implicit.", "3.4.4"],
        ["R-9", "Physical table `app_user`; `TIMESTAMPTZ` for timestamps", "`user` is reserved in PostgreSQL; Django uses aware datetimes.", "3.4.1"],
        ["R-10", "ReportLab for PDF export (not in the synopsis stack)", "A PDF library is needed for FR-11.4; CSV uses the standard library.", "3.6.7"],
        ["R-11", "Composite foreign key (resume_id, candidate_id) in APPLICATION; ON DELETE SET NULL (resume_id)", "Guarantee that an application uses the applicant’s own resume; allow erasure.", "3.4.4, 3.4.5"],
        ["R-12", "“Active resume” = most recent upload", "Avoids a new column.", "3.4.3"],
        ["R-13", "Django 5.2 LTS (not 6.x)", "Synopsis says 5.x; 5.2 is supported to April 2028 {cite:djangodl}. IGNOU asks for latest versions.", "1.7"],
        ["R-14", "OCR excluded; image-only PDFs rejected", "Libraries named extract embedded text only.", "1.5, 3.5.1"],
        ["R-15", "Server-rendered Bootstrap pages; React not used", "Synopsis says “optionally React”.", "1.7"],
        ["R-16", "DFD Level 1 with process 8.0 and store D7; Level-2 flows F19, F32", "Balance with Level 0, which has the Administrator.", "2.7.2, 2.7.3"],
        ["R-17", "Only w_{1} stored; initial w_{1} = w_{2} = 0.5", "Guarantees w_{1} + w_{2} = 1; neutral starting value to be calibrated.", "3.5.8"],
        ["R-18", "Semantic component clipped at 0; TF-IDF as selectable backend and baseline", "Keeps the score in 0–100; objective O3 needs both vectorisations.", "3.5.3, 3.5.6"],
        ["R-19", "Stored `parsed_text` is identity-stripped", "Fairness and privacy.", "3.5.12"],
        ["R-20", "Embedding by overlapping windows, mean-pooled", "Model input limit of 256 word pieces.", "3.5.5"],
        ["R-21", "Session authentication for web and API", "Synopsis allows “sessions/tokens”.", "6.2"],
        ["R-22", "21 use cases instead of 12", "Every functional requirement covered.", "2.7.4"],
    ], [1.1, 6.0, 7.0, 1.9], "refine", "Design refinements and additions relative to the approved synopsis (all to be confirmed by the guide)", size=8.6)
    d.h2("Clarifications of inconsistencies inside the synopsis")
    d.tbl(["ID", "Observation", "Resolution"], [
        ["S-1", "Text and Gantt chart say about 14 weeks with overlapping tasks; the PERT table’s finish-to-start dependencies sum to 17 weeks.", "17-week baseline adopted; 14 weeks only by fast-tracking (Sec. 2.5.4)."],
        ["S-2", "FR-9 includes status “interview”; the APPLICATION check allows only applied / shortlisted / rejected.", "R-6."],
        ["S-3", "DFD Level 1 has no Administrator although Level 0 has; seven processes versus eight modules.", "R-16."],
        ["S-4", "Module 8 does not appear in the PERT table.", "R-4."],
        ["S-5", "Section 5.2 relies on synonym handling but no data structure stores synonyms.", "R-3."],
        ["S-6", "APPLICATION contains both candidate_id and resume_id although resume_id determines candidate_id (a transitive dependency in a table claimed to be in 3NF).", "Kept deliberately and protected by a composite foreign key (Sec. 3.4.5, R-11)."],
        ["S-7", "The formula is called “illustrative”; the vector representation and the values of w_{1}, w_{2} are not given.", "Specified in Sec. 3.5; defaults flagged as uncalibrated (R-17)."],
    ], [1.1, 8.3, 6.6], "synincons", "Clarifications of inconsistencies in the synopsis", size=9)
    d.h2("Mapping of synopsis sections to this report")
    d.tbl(["Synopsis section", "Content", "Report section"], [
        ["1", "Title", "Cover; used verbatim throughout"],
        ["2.1, 2.2", "Introduction; objectives O1–O9", "1.1, 1.3"],
        ["3", "Project category", "1.4"],
        ["4", "Tools, hardware, software", "1.7"],
        ["5.1, 5.2", "Problem definition; literature / existing systems", "1.2; 2.2"],
        ["5.3, 5.4", "Functional and non-functional requirements", "2.6.4; 2.6.5"],
        ["5.5", "Planning, Gantt chart, PERT", "2.5"],
        ["6", "Scope (in, out, future)", "1.5; 8.2"],
        ["7.1–7.5", "DFD 0, 1, 2; use case; architecture", "2.7.1–2.7.4; 3.2"],
        ["8", "Database design, ER, tables", "2.7.9; 3.4"],
        ["9.1–9.8", "Eight modules", "3.6.1–3.6.8"],
        ["9.9, 9.10", "List of reports; implementation methodology", "Ch. 7; 2.4"],
        ["10", "Network architecture", "3.2.2"],
        ["11", "Security mechanisms", "Ch. 6"],
        ["12", "Future scope", "8.2"],
        ["13", "Bibliography", "Bibliography (all ten items cited)"],
    ], [3.0, 7.0, 6.0], "synmap", "Mapping of the approved synopsis to the report", size=9.3)
    d.p("**Items on which the guide’s confirmation is needed:** all entries R-1 to R-22; the 17-week baseline (S-1); the initial weights (R-17); the PDF library (R-10); the Django version (R-13); and whether the approval letter contained reformulation suggestions, which IGNOU requires to be incorporated (Section II, note iii) – none is known to the author of this report.")


def appendix_b(d):
    d.chapter("Requirements Traceability Matrix", label="B")
    d.p("The matrix links each approved objective to the functional requirements, the module, the use cases and the test cases that verify it. All test cases are **designed but not executed**.")
    d.tbl(["Req.", "Obj.", "Module", "Use cases", "Unit tests", "Integration / system / security tests"], [
        ["FR-1", "O1, O7", "1", "UC-01, 02", "TC-UNIT-M1-01…08", "TC-INT-01, 11; TC-SEC-03, 04, 07, 08, 10"],
        ["FR-2", "O1", "2", "UC-03, 04", "TC-UNIT-M2-01…04", "TC-INT-01; TC-SEC-06; TC-SYS-F1, F5"],
        ["FR-3", "O2, O3", "2", "UC-05, 06", "TC-UNIT-M2-05…16", "TC-INT-02, 03; TC-SYS-F5, F6"],
        ["FR-4", "O1", "3", "UC-07, 12", "TC-UNIT-M3-01…07", "TC-INT-04, 08; TC-SYS-F2"],
        ["FR-5", "O3, O4", "4", "UC-11", "TC-UNIT-M4-01…14", "TC-INT-05, 06; TC-SYS-F7, R1, P1"],
        ["FR-6", "O4", "4", "UC-13", "TC-UNIT-M4-12", "TC-SYS-F4, F8"],
        ["FR-7", "O5", "5", "UC-08", "TC-UNIT-M5-01…06", "TC-INT-08, 09; TC-SYS-F1, F8, P3"],
        ["FR-8", "O6", "6", "UC-09, 10", "TC-UNIT-M6-01…04", "TC-INT-05; TC-SYS-F1"],
        ["FR-9", "O6", "6", "UC-15", "TC-UNIT-M6-05…07", "TC-INT-07; TC-SYS-F2"],
        ["FR-10", "O7", "8", "UC-18…21", "TC-UNIT-M8-01…07", "TC-INT-02, 06; TC-SYS-F3; TC-SEC-11"],
        ["FR-11", "O8", "7", "UC-13, 16, 17", "TC-UNIT-M7-01…06", "TC-INT-10; TC-SYS-F2"],
        ["NFR-1…3", "O4, O5", "4, 5", "–", "–", "TC-SYS-P1, P2, P3"],
        ["NFR-4, 5", "O7", "1, all", "–", "–", "TC-SEC-01…12"],
        ["NFR-6…8", "O9", "All", "–", "–", "TC-SYS-U1, U2, C1; code review"],
        ["NFR-9, 10, 13", "O4", "4, 2, 8", "–", "TC-UNIT-M4-05", "TC-SYS-R1; TC-INT-03, 07"],
        ["NFR-12", "O7", "2", "–", "–", "TC-SYS-PR1; TC-INT-09"],
        ["–", "O9", "All", "–", "–", "Evidence: this report (analysis, design, test design, documentation)"],
    ], [1.9, 1.5, 1.5, 2.2, 3.4, 5.5], "trace", "Requirements traceability matrix", size=8.6)


def appendix_c(d):
    d.chapter("Summary of Formulas", label="C")
    d.tbl(["Quantity", "Formula", "Where used"], [
        ["Smoothed inverse document frequency", "idf(t) = ln((1 + n) / (1 + df(t))) + 1", "TF-IDF baseline, Sec. 3.5.3"],
        ["TF-IDF weight", "w(t, d) = tf(t, d) × idf(t), then divided by the Euclidean length", "Sec. 3.5.3"],
        ["Cosine similarity", "cos(a, b) = (a · b) / (‖a‖ ‖b‖)", "Sec. 3.5.6"],
        ["Semantic component", "S_{sem} = max(0, cos(e_{r}, e_{j}))", "Sec. 3.5.6"],
        ["Document embedding from windows", "e = (Σ e_{i}) / ‖Σ e_{i}‖", "Sec. 3.5.5"],
        ["Weighted skill overlap", "WSO = Σ_{s ∈ S_{r} ∩ S_{j}} w_{j}(s) / Σ_{s ∈ S_{j}} w_{j}(s)", "Sec. 3.5.7"],
        ["Match score (approved formula)", "MS = 100 × (w_{1} × cosine_similarity + w_{2} × weighted_skill_overlap), w_{1} + w_{2} = 1", "Sec. 3.5.8"],
        ["Experience", "years = round(min(12⁻¹ × Σ months of merged intervals, 50), 1)", "Sec. 3.5.1"],
        ["Function points", "AFP = UFP × (0.65 + 0.01 × TDI)", "Sec. 2.5.2"],
        ["CPM times", "EF = ES + duration; float = LS − ES", "Sec. 2.5.4"],
        ["Cosine distance (pgvector `<=>`)", "distance = 1 − cos", "Sec. 3.5.6, 3.5.10"],
        ["Discounted cumulative gain {cite:ndcg}", "DCG@k = Σ_{i=1..k} (2^{rel_{i}} − 1) / log_{2}(i + 1); nDCG@k = DCG@k / ideal DCG@k", "Sec. 5.7"],
    ], [4.8, 8.0, 3.2], "formulas", "Formulas used in the report", size=9.2)


def appendix_d(d):
    d.chapter("Test Data Specification", label="D")
    d.p("The evaluation and several test cases need resumes and job descriptions. This appendix specifies how they will be prepared. **No such data set exists yet.**")
    d.h2("Synthetic resumes")
    d.bl([
        "Generate resumes from a few layout templates (single column, two column, tabular skills) in DOCX, and convert to PDF, so that the same content exists in both formats (TC-SYS-F5).",
        "Control variables per resume: set of skills drawn from the skill master (with some written as aliases), number and dates of jobs (including overlapping periods and “Present”), education level, and the presence or absence of headings.",
        "Write the generator’s ground truth (skills, experience in years, education level) to a CSV file so that parsing metrics can be computed (Sec. 5.7).",
        "Use fictitious names and contact details; never reuse real persons’ data.",
    ])
    d.h2("Job descriptions")
    d.p("Write several jobs per skill domain (for example web development, data science, database administration, testing) with required skills and weights chosen by the student; include pairs that are semantically related but lexically different, and unrelated pairs, to support TC-SYS-F7.")
    d.h2("Consented real resumes (optional)")
    d.p("If real resumes are used, obtain written consent that states the purpose, who will see the data, how long it is kept and how to withdraw; remove names and contact details before storing; and keep the consent forms separately: [[CONSENT FORM TEMPLATE AND COUNT]].")
    d.h2("Rating rubric for ground truth")
    d.tbl(["Grade", "Meaning for a resume–job pair"], [
        ["0", "No fit: most required skills absent and the background is unrelated."],
        ["1", "Weak fit: a few required skills; major gaps."],
        ["2", "Good fit: most required skills; minor gaps."],
        ["3", "Strong fit: all or nearly all required skills and a suitable background."],
    ], [2.0, 14.0], "rubric", "Rubric for the human ratings", size=9.5, align=["center", "left"])


def glossary(d):
    d.front("Glossary")
    terms = [
        ("Applicant Tracking System (ATS)", "Software that collects, parses and tracks job applications."),
        ("Alias", "An alternative name or abbreviation of a skill, for example “ML” for machine learning."),
        ("Audit log", "An append-only record of important actions, kept for traceability."),
        ("Candidate", "A job seeker who uses the system."),
        ("Chunk / window", "A part of a long text embedded separately because of the model’s input limit."),
        ("Content-based filtering", "Recommending items whose content is similar to a profile of the user’s interests."),
        ("Cosine similarity", "The cosine of the angle between two vectors; a measure of how similar their directions are."),
        ("Critical path", "The longest sequence of dependent activities, which determines the project duration."),
        ("Data flow diagram (DFD)", "A diagram of processes, data stores, external entities and the data flows between them."),
        ("Dense embedding", "A fixed-length real-valued vector that represents the meaning of a text."),
        ("Entity–relationship (ER) model", "A conceptual data model of entities, attributes and relationships."),
        ("Function point", "A unit of software size derived from inputs, outputs, inquiries and files."),
        ("Gantt chart", "A bar chart showing activities against time."),
        ("HNSW", "Hierarchical Navigable Small World, a graph index for approximate nearest-neighbour search."),
        ("Identity stripping", "Removal of names, contact details and demographic statements from text before scoring."),
        ("Increment", "A part of the system built, tested and integrated as one step."),
        ("Inverse document frequency", "A weight that is larger for terms that occur in fewer documents."),
        ("Lemmatisation", "Reducing a word to its dictionary form, for example “databases” to “database”."),
        ("Match score", "A number from 0 to 100 describing how well a resume fits a job according to the approved formula."),
        ("Named-entity recognition", "Finding names of persons, organisations, dates and similar items in text."),
        ("Normalisation (database)", "Organising tables to reduce redundancy and update anomalies."),
        ("Normalisation (vector)", "Scaling a vector to unit length."),
        ("PERT", "Program Evaluation and Review Technique; a network method for scheduling."),
        ("pgvector", "A PostgreSQL extension that adds a vector type, distance operators and vector indexes."),
        ("Recruiter", "A user who posts jobs and reviews applicants on behalf of an organisation."),
        ("Resume parsing", "Converting a resume document into structured fields."),
        ("Role-based access control (RBAC)", "Granting permissions according to a user’s role."),
        ("Sentence embedding", "An embedding of a sentence or short passage produced by a model such as Sentence-BERT."),
        ("Skill master", "The controlled list of canonical skills, with categories and aliases."),
        ("Skill gap", "A skill required by a job that is missing among its applicants."),
        ("State machine", "A model that defines the states of an object and the allowed transitions."),
        ("Term frequency–inverse document frequency (TF-IDF)", "A weighting of terms that combines how often a term occurs in a document with how rare it is in the corpus."),
        ("Weighted skill overlap (WSO)", "The share of the total importance of a job’s required skills that a resume covers."),
        ("Wireframe", "A simple drawing of a screen layout made before development."),
    ]
    d.tbl(["Term", "Meaning"], [[a, b] for a, b in terms], [5.2, 10.8], None, "", size=9.8, first_col_bold=True)


def cd_page(d):
    d.front("Compact Disc (CD) of Executable Files")
    d.callout("pend", "PENDING – CANNOT EXIST YET.", "IGNOU rule VI.1(v) requires a CD containing the executable files of the complete project to be attached to the **last page** of the report, not sent separately, and an identical copy to be carried to the viva-voce. Because the application has not been developed, no such CD can be prepared. Attach it here when the system is complete.")
    d.p("")
    d.p("[ Attach CD here ]", align="center", size=14, bold=True)


def run(d):
    bibliography(d)
    appendix_a(d)
    appendix_b(d)
    appendix_c(d)
    appendix_d(d)
    glossary(d)
    cd_page(d)
