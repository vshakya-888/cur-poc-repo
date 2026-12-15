from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from c_refs import REFS


def bibliography(d):
    d.front("Bibliography")
    d.p("References are numbered in order of first citation in the text (IEEE style). Web resources carry an access date only where the page was opened while preparing this report.", size=10.5, italic=True)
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
    d.p("This appendix lists every place where this report refines or clarifies the approved synopsis, so that the project guide can review each decision. The approved title, objectives, modules, entities and scoring formula are unchanged.")
    d.h2("Design refinements and additions")
    d.p("Each refinement adds detail to the approved design or corrects an inconsistency in it. The last column states whether the refinement adds data or behaviour that the synopsis does not state, so that it needs the project guide’s confirmation; none of them changes an approved objective, the approved modules, the approved entities or the match-score formula.")
    d.tbl(["ID", "Refinement", "Reason", "Report", "Guide to confirm"], [
        ["R-1", "Column `is_active` in USER", "Administrators must be able to deactivate accounts (FR-10, “manage users”).", "3.4.3", "Yes – schema addition"],
        ["R-2", "Column `embedding VECTOR(384)` in JOB", "Cosine similarity needs the job vector (objective O3); stored to avoid recomputation.", "3.4.3", "Yes – schema addition"],
        ["R-3", "Column `aliases TEXT[]` in SKILL", "Synonym handling promised in Section 5.2 of the synopsis (“ML” versus “machine learning”).", "3.4.3, 3.5.7", "Yes – schema addition"],
        ["R-4", "Module 8 scheduled inside activities D and G", "The synopsis PERT table has no task for Module 8; the skill master is needed before parsing.", "2.5.1", "Yes – schedule allocation"],
        ["R-5", "Columns `semantic_score`, `skill_score` in APPLICATION", "Store the two components of the approved formula for explanation and the skill-gap report.", "3.4.3", "Yes – schema addition"],
        ["R-6", "Status value `interview` in APPLICATION", "FR-9 lists it; the synopsis CHECK constraint omitted it.", "3.4.3, 2.7.7", "Yes – corrects an inconsistency"],
        ["R-7", "Tables AUDIT_LOG and SYSTEM_CONFIG", "Module 8 (“configure scoring weights”, “review audit logs”) and Section 11 of the synopsis need storage for them.", "3.4.3", "Yes – new tables"],
        ["R-8", "NOT NULL, CHECK and ON DELETE rules; UNIQUE on profile user ids, on (job, candidate) and on (candidate, job)", "The synopsis marks keys and says constraints are “proper” but does not list them. The two business-rule uniques (one application per candidate and job; one recommendation per pair) are new rules.", "3.4.4", "Yes – business rules"],
        ["R-9", "Physical table `app_user`; `TIMESTAMPTZ` columns", "`user` is reserved in PostgreSQL; Django stores aware datetimes.", "3.4.1", "No – naming and type detail"],
        ["R-10", "ReportLab for PDF export", "FR-11 requires PDF export; the synopsis stack names no PDF library (CSV uses the standard library).", "3.6.7", "Yes – library outside the listed stack"],
        ["R-11", "Composite foreign key (resume_id, candidate_id) in APPLICATION", "Guarantees that an application uses the applicant’s own resume; allows erasure of a resume.", "3.4.4, 3.4.5", "Yes – schema addition"],
        ["R-12", "“Active resume” = most recent upload", "Avoids a new column.", "3.4.3", "No – derived rule"],
        ["R-13", "Django 5.2 LTS (not 6.x)", "The synopsis says 5.x; 5.2 is supported to April 2028 {cite:djangodl}; IGNOU asks for the latest versions.", "1.7", "Yes – version choice"],
        ["R-14", "Resumes are assumed to be text-based; no OCR", "The libraries named in the synopsis extract embedded text only; scanned images are rejected with a message.", "1.5, 3.5.1", "Yes – assumption on scope"],
        ["R-15", "Server-rendered Bootstrap pages; React not used", "The synopsis lists React as optional.", "1.7", "No – within the synopsis"],
        ["R-16", "DFD Level 1 with process 8.0 and store D7; Level-2 flows F19, F32", "Balances Level 1 with Level 0, which has the Administrator.", "2.7.2, 2.7.3", "No – diagram correction (D7 follows R-7)"],
        ["R-17", "Only w_{1} stored; w_{1} = w_{2} = 0.5 as the initial value", "Guarantees w_{1} + w_{2} = 1. The 50:50 split is an **assumed, illustrative** starting value: no calibration or experiment supports it.", "3.5.8", "Yes – assumed value"],
        ["R-18", "Semantic component clipped at 0; TF-IDF as selectable backend and baseline", "Keeps the score in 0–100; objective O3 requires both vectorisations.", "3.5.3, 3.5.6", "No – within objective O3"],
        ["R-19", "Stored `parsed_text` is identity-stripped before scoring", "Privacy and bias reduction; the synopsis lists bias checks as future scope, so this is an added behaviour.", "3.5.12", "Yes – added behaviour"],
        ["R-20", "Embedding by overlapping windows, mean-pooled", "The model’s default input limit is 256 word pieces {cite:allminilm}.", "3.5.5", "No – implementation detail"],
        ["R-21", "Session authentication for web and API", "The synopsis allows “sessions/tokens”.", "6.2", "No – within the synopsis"],
        ["R-22", "21 use cases instead of 12", "Every functional requirement is covered by a use case.", "2.7.4", "No – analysis detail"],
        ["R-23", "Consent notice at registration; retention periods (12 months; audit log 24 months)", "Proposed privacy controls under the DPDP Act, 2023 {cite:dpdp}; the synopsis states no retention policy.", "6.7", "Yes – added policy"],
    ], [1.1, 4.6, 6.1, 1.7, 2.5], "refine", "Design refinements and additions relative to the approved synopsis", size=8.3)
    d.h2("Clarifications of inconsistencies inside the synopsis")
    d.tbl(["ID", "Observation", "Treatment in this report"], [
        ["S-1", "Schedule. Section 5.5 of the synopsis says about 14 weeks and its Gantt chart ends at week 14 with overlapping activities (start times A 0, B 2, C 3, D 4, E 6, F 8, G 9.5, H 11, I 12.5). Its PERT table (same durations) lists predecessors that, read as finish-to-start, give 17 weeks along A–B–C–D–E–(F or G)–H–I. The two differ by three weeks of overlap ({tab:overlap}).", "The Gantt chart (14 weeks) is the schedule used. 17 weeks is shown only as the strict reading of the PERT table and is **not** treated as approved. **Guide to confirm** that the overlaps are intended."],
        ["S-2", "FR-9 includes status “interview”; the APPLICATION check allows only applied / shortlisted / rejected.", "R-6."],
        ["S-3", "DFD Level 1 has no Administrator although Level 0 has; seven processes versus eight modules.", "R-16."],
        ["S-4", "Module 8 does not appear in the PERT table or Gantt chart.", "R-4."],
        ["S-5", "Section 5.2 relies on synonym handling but no data structure stores synonyms.", "R-3."],
        ["S-6", "APPLICATION contains both candidate_id and resume_id although resume_id determines candidate_id (a transitive dependency in a table described as 3NF).", "Kept deliberately and protected by a composite foreign key (Sec. 3.4.5, R-11)."],
        ["S-7", "The formula is called “illustrative”; the vector representation and the values of w_{1}, w_{2} are not given.", "Specified in Sec. 3.5; the 50:50 weights are an assumed value (R-17)."],
        ["S-8", "The text under the PERT table says the critical path runs through the recommendation engine (F). In the approved Gantt chart, modules 6–7 (G) finish at week 11.5 and F at week 10, and F and G have equal durations in the PERT table.", "Reported in Sec. 2.5.4. **Guide to confirm** which of F and G is intended on the critical path."],
    ], [1.1, 9.4, 5.5], "synincons", "Clarifications of inconsistencies in the synopsis", size=8.6)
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
    d.p("The refinements R-1 to R-23 and the clarifications S-1 to S-8 are recorded for review by the project guide.")


TRACE = [
    # requirement, objectives, module, use cases, test cases
    ("FR-1.1, 1.2, 1.3, 1.7", "O1, O7", "1", "UC-01", "TC-UNIT-M1-01…04"),
    ("FR-1.4", "O7", "1", "UC-02", "TC-UNIT-M1-05…07; TC-SEC-08, 10"),
    ("FR-1.5", "O7", "1", "UC-01, 02", "TC-SEC-07"),
    ("FR-1.6", "O7", "1", "all", "TC-UNIT-M1-08; TC-INT-11; TC-SEC-04"),
    ("FR-2.1", "O1", "2", "UC-03", "TC-UNIT-M2-17"),
    ("FR-2.2", "O1", "2", "UC-04", "TC-UNIT-M2-01…04; TC-SEC-06"),
    ("FR-2.3", "O1", "2", "UC-04", "TC-UNIT-M2-20"),
    ("FR-2.4", "O1", "2", "UC-04", "TC-SEC-06, 12"),
    ("FR-3.1", "O2", "2", "UC-05", "TC-UNIT-M2-05…07"),
    ("FR-3.2", "O2", "2", "UC-05", "TC-UNIT-M2-18"),
    ("FR-3.3", "O2", "2", "UC-05", "TC-UNIT-M2-19"),
    ("FR-3.4", "O2", "2", "UC-05", "TC-UNIT-M2-08…10"),
    ("FR-3.5", "O2", "2", "UC-05", "TC-UNIT-M2-11…13; TC-INT-02; TC-SYS-F5, F6"),
    ("FR-3.6", "O2", "2", "UC-06", "TC-UNIT-M2-21"),
    ("FR-3.7", "O3", "2", "UC-05", "TC-UNIT-M2-15"),
    ("FR-4.1, 4.2", "O1", "3", "UC-12", "TC-UNIT-M3-01…03; TC-INT-04"),
    ("FR-4.3", "O1", "3", "UC-12", "TC-UNIT-M3-05; TC-INT-08"),
    ("FR-4.4", "O3", "3", "UC-12", "TC-UNIT-M3-01, 04"),
    ("FR-4.5", "O1", "3", "UC-12", "TC-UNIT-M3-06"),
    ("FR-4.6", "O1", "3", "UC-07", "TC-UNIT-M3-07"),
    ("FR-5.1", "O3, O4", "4", "UC-11", "TC-UNIT-M4-01…04, 06…11, 13, 14; TC-SYS-F7"),
    ("FR-5.2", "O4", "4", "UC-11", "TC-INT-05"),
    ("FR-5.3", "O4", "4", "UC-11", "TC-UNIT-M4-05; TC-SYS-R1"),
    ("FR-5.4", "O4", "4", "UC-11", "TC-INT-06"),
    ("FR-6.1", "O4", "4", "UC-13", "TC-UNIT-M4-12; TC-SYS-F4"),
    ("FR-6.2", "O4", "4", "UC-13", "TC-UNIT-M4-04, 06, 07"),
    ("FR-6.3", "O4", "4", "UC-13", "TC-UNIT-M4-15"),
    ("FR-7.1, 7.2", "O5", "5", "UC-08", "TC-UNIT-M5-01, 02; TC-INT-08"),
    ("FR-7.3", "O5", "5", "UC-08", "TC-UNIT-M5-03, 05"),
    ("FR-7.4", "O5", "5", "UC-08", "TC-UNIT-M5-04"),
    ("FR-7.5", "O5", "5", "UC-08", "TC-UNIT-M5-07"),
    ("FR-8.1", "O6", "6", "UC-09", "TC-UNIT-M6-01…04; TC-INT-05"),
    ("FR-8.2", "O6", "6", "UC-10", "TC-SYS-F1"),
    ("FR-9.1", "O6", "6", "UC-15", "TC-UNIT-M6-05, 06"),
    ("FR-9.2", "O6", "6", "UC-15", "TC-UNIT-M6-07; TC-INT-07"),
    ("FR-10.1", "O7", "8", "UC-18", "TC-UNIT-M8-01…03; TC-INT-02"),
    ("FR-10.2", "O7", "8", "UC-19", "TC-UNIT-M8-07"),
    ("FR-10.3", "O7", "8", "UC-20", "TC-UNIT-M8-04, 05; TC-INT-06"),
    ("FR-10.4", "O7", "8", "UC-21", "TC-SYS-F3"),
    ("FR-10.5", "O7", "8", "UC-21", "TC-UNIT-M8-06; TC-SEC-11"),
    ("FR-11.1", "O8", "7", "UC-13, 16", "TC-UNIT-M7-01"),
    ("FR-11.2", "O8", "7", "UC-16", "TC-UNIT-M7-02; TC-INT-10"),
    ("FR-11.3", "O8", "7", "UC-16", "TC-UNIT-M7-03"),
    ("FR-11.4", "O8", "7", "UC-17", "TC-UNIT-M7-04, 05; TC-SYS-F2"),
    ("FR-11.5", "O5, O8", "5, 7", "UC-08", "TC-UNIT-M5-01, 02; TC-SYS-F8"),
    ("FR-11.6", "O8", "7", "UC-16", "TC-UNIT-M7-07"),
    ("NFR-1", "O4", "4", "–", "TC-SYS-P1"),
    ("NFR-2", "O2", "2", "–", "TC-SYS-P2"),
    ("NFR-3", "O5", "5", "–", "TC-SYS-P3; TC-UNIT-M5-06"),
    ("NFR-4", "O7", "1, all", "–", "TC-SEC-01…12"),
    ("NFR-5", "O7", "1, 2", "–", "TC-SEC-06, 08, 09"),
    ("NFR-6", "O9", "all", "–", "TC-SYS-U1, U2"),
    ("NFR-7, 8", "O9", "all", "–", "Design and code review (no test case)"),
    ("NFR-9", "O4", "4", "–", "TC-UNIT-M4-05; TC-SYS-R1"),
    ("NFR-10", "O2", "2", "–", "TC-UNIT-M2-14; TC-INT-03"),
    ("NFR-11", "O9", "all", "–", "TC-SYS-C1"),
    ("NFR-12", "O7", "2", "–", "TC-SYS-PR1; TC-INT-09"),
    ("NFR-13", "O7", "6, 8", "–", "TC-INT-07"),
]


def appendix_b(d):
    d.chapter("Requirements Traceability Matrix", label="B")
    d.p("The matrix links each functional and non-functional requirement to the approved objective it serves, the module, the use cases and the test cases that verify it. Objective O9 (software-engineering practice and documentation) is evidenced by the report itself. The test cases are **specifications**; their execution is not reported (Sec. 5.8).")
    d.tbl(["Requirement", "Objective", "Module", "Use cases", "Test cases"], [list(r) for r in TRACE], [3.0, 1.7, 1.6, 2.1, 7.6], "trace", "Requirements traceability matrix", size=8.4)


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
        ["Experience", "years = round(min((Σ months of merged intervals) ÷ 12, 50), 1)", "Sec. 3.5.1"],
        ["Function points", "AFP = UFP × (0.65 + 0.01 × TDI)", "Sec. 2.5.2"],
        ["CPM times", "EF = ES + duration; float = LS − ES", "Sec. 2.5.4"],
        ["Cosine distance (pgvector `<=>`)", "distance = 1 − cos", "Sec. 3.5.6, 3.5.10"],
        ["Discounted cumulative gain {cite:ndcg}", "DCG@k = Σ_{i=1..k} (2^{rel_{i}} − 1) / log_{2}(i + 1); nDCG@k = DCG@k / ideal DCG@k", "Sec. 5.7"],
    ], [4.8, 8.0, 3.2], "formulas", "Formulas used in the report", size=9.2)


def appendix_d(d):
    d.chapter("Test Data Specification", label="D")
    d.p("The evaluation and several test cases need resumes and job descriptions. This appendix specifies how they are to be prepared.")
    d.h2("Synthetic resumes")
    d.bl([
        "Generate resumes from a few layout templates (single column, two column, tabular skills) in DOCX, and convert to PDF, so that the same content exists in both formats (TC-SYS-F5).",
        "Control variables per resume: set of skills drawn from the skill master (with some written as aliases), number and dates of jobs (including overlapping periods and “Present”), education level, and the presence or absence of headings.",
        "Write the generator’s ground truth (skills, experience in years, education level) to a CSV file so that parsing metrics can be computed (Sec. 5.7).",
        "Use fictitious names and contact details; never reuse real persons’ data.",
    ])
    d.h2("Job descriptions")
    d.p("Write several jobs per skill domain (for example web development, data science, database administration, testing) with required skills and weights chosen by the developer; include pairs that are semantically related but lexically different, and unrelated pairs, to support TC-SYS-F7.")
    d.h2("Consented real resumes (optional)")
    d.p("If real resumes are used, written consent is obtained that states the purpose, who will see the data, how long it is kept and how to withdraw; names and contact details are removed before storing; and the consent forms are kept separately from the data.")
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
    d.front("Compact Disc (CD) of Project Files")
    d.spacer(40)
    d.p("[ Attach CD here ]", align="center", size=14, bold=True)


def run(d):
    bibliography(d)
    appendix_a(d)
    appendix_b(d)
    appendix_c(d)
    appendix_d(d)
    glossary(d)
    cd_page(d)
