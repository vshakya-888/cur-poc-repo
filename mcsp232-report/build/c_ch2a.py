DG = "/agent/repos/cur-poc-repo/mcsp232-report/diagrams/"


def run(d):
    d.chapter("System Analysis")
    d.status("Complete (as analysis)", "Not applicable", "Not applicable")

    # ------------------------------------------------------------ 2.1
    d.h2("Identification of Need")
    d.p("The need for the system arises from three observations that follow directly from the problem definition in Chapter 1: recruiters cannot read every resume carefully; keyword matching misses semantically equivalent wording; and candidates are not shown jobs that suit their complete profile. {tab:needs} translates these observations into stakeholder needs and shows the system capability that answers each need.")
    d.tbl(["Need", "Stakeholder", "Statement of need", "System capability", "Requirement"], [
        ["N1", "Recruiter", "Reduce the time spent reading resumes for one vacancy.", "Automatic parsing and ranked shortlist", "FR-3, FR-6"],
        ["N2", "Recruiter", "Compare candidates by a consistent, explainable measure.", "Composite match score with matched / missing skills", "FR-5, FR-6"],
        ["N3", "Recruiter", "Avoid missing candidates who word a skill differently.", "Embedding similarity and alias-aware skill matching", "FR-3.5, FR-5"],
        ["N4", "Recruiter", "Track where each applicant stands in the process.", "Application status workflow", "FR-8, FR-9"],
        ["N5", "Candidate", "Discover jobs that suit the whole profile, not only a keyword.", "Content-based job recommendations", "FR-7"],
        ["N6", "Candidate", "Know the status of each application.", "Application tracking view", "FR-8"],
        ["N7", "Management / Administrator", "Obtain consolidated statistics and skill-gap information.", "Reports and dashboard", "FR-11"],
        ["N8", "Administrator", "Control who can do what, and keep an audit trail.", "RBAC, user management, audit log", "FR-1, FR-10"],
        ["N9", "All", "Keep personal data confidential and use it fairly.", "Security design; human-in-the-loop; blind-text option", "NFR-Sec, Chapter 6"],
    ], [1.0, 2.4, 5.0, 5.0, 2.6], "needs", "Stakeholder needs and system response", size=9)
    d.h3("Fact-finding methods")
    d.p("IGNOU expects the student to decide how requirements are collected and to evaluate them {cite:ignou}. {tab:factfind} records the fact-finding techniques planned for this project and what has actually been done so far, so that no activity is claimed that has not taken place.")
    d.tbl(["Technique", "Purpose", "Status"], [
        ["Document analysis: approved synopsis, IGNOU guidelines, product documentation of the chosen libraries", "Derive scope, objectives, mandatory report content, technical constraints.", "{{ok:Done}} (basis of this report)"],
        ["Literature and existing-system review (Sec. 2.2)", "Identify proven techniques and known pitfalls (semantic matching, bias).", "{{ok:Done}}"],
        ["Observation of existing job portals and applicant-tracking workflows", "Collect typical screens, fields and workflows.", "{{ph:Student to perform and summarise}}"],
        ["Interviews or questionnaire with 3–5 recruiters and 5–10 job seekers", "Validate needs N1–N9 and the report/dashboard content.", "{{ph:Optional – not done; record any real responses here}}"],
        ["Sample document collection (synthetic or consented resumes and job descriptions)", "Create test data for parsing and ranking evaluation (Appendix D).", "{{pend:Pending}}"],
    ], [6.5, 6.0, 3.5], "factfind", "Fact-finding techniques and their status", size=9.5)

    # ------------------------------------------------------------ 2.2
    d.h2("Existing System and Literature Review")
    d.h3("Existing practice")
    d.p("In the manual process, a recruiter downloads resumes from e-mail or a portal, reads them, and records a shortlist in a spreadsheet. Job portals add keyword and filter search; many Applicant Tracking Systems (ATS) parse resumes into fields and rank by keyword frequency or Boolean match against the job description. The synopsis observes that such tools capture little semantic similarity and may reject suitable resumes that are not formatted the way the ATS expects.")
    d.h3("Techniques from the literature")
    d.bl([
        "**Vector-space model and TF-IDF.** Salton, Wong and Yang represented documents as term-weight vectors and ranked them by similarity to a query {cite:salton75}. Term weighting by term frequency and inverse document frequency descends from Spärck Jones’s statistical interpretation of term specificity {cite:sparck} and was refined empirically by Salton and Buckley {cite:salton88}. Standard textbook treatment is in Manning, Raghavan and Schütze {cite:manning}.",
        "**Dense sentence embeddings.** BERT-style transformers {cite:bert} produce contextual token representations; Sentence-BERT fine-tunes them with Siamese networks so that sentences and short paragraphs map to vectors whose cosine similarity reflects meaning {cite:sbert}. Compact distilled models such as MiniLM {cite:minilm} and its sentence-transformers release all-MiniLM-L6-v2 {cite:allminilm} give 384-dimensional vectors at modest computational cost, which is the vector size fixed by the synopsis (`VECTOR(384)`).",
        "**Resume parsing and ranking with deep models.** Bhatia et al. built a heuristic resume parser and used BERT sentence-pair classification to rank candidates against a job description, reporting 100 % parsing accuracy on LinkedIn-format resumes and 72.77 % accuracy on a proxy task (deciding whether two job descriptions belong to the same candidate) {cite:bhatia}. Two lessons are relevant here: structure and format strongly affect parsing quality, and the absence of labelled ground truth for “suitability” makes evaluation difficult.",
        "**Content-based recommendation.** Content-based filtering recommends items whose content representation is close to a profile of the user’s interests {cite:lops}. In this project the “item” is a job and the “profile” is the candidate’s resume.",
        "**Fairness and accountability.** Raghavan et al. found that vendors of algorithmic hiring tools seldom disclose how bias is examined {cite:raghavan}, and a reported withdrawal of an experimental recruiting tool illustrates the risk of learning from historical hiring data {cite:dastin}. These works motivate the transparent, non-learned scoring formula and the human-in-the-loop design adopted here.",
    ])
    d.h3("Comparison and gap analysis")
    d.tbl(["Criterion", "Manual screening", "Keyword portal / basic ATS", "Proposed system"], [
        ["Semantic understanding", "Human judgement", "None (literal terms)", "Sentence embeddings + alias-aware skill matching"],
        ["Consistency", "Varies with reader and fatigue", "Consistent but shallow", "Deterministic score for the same inputs and configuration"],
        ["Explainability", "Informal notes", "Keyword hit count", "Score split into semantic and skill components; matched and missing skills shown"],
        ["Candidate-side discovery", "Not applicable", "Filters and keyword search", "Personalised ranked recommendations from the resume"],
        ["Throughput", "Low", "High", "High after one-time embedding of each document"],
        ["Bias control", "Depends on person", "Rarely documented", "Protected attributes excluded from scored text; human makes the decision; audit log"],
        ["Cost / dependencies", "Staff time", "Licence fees", "Open-source stack; pre-trained model downloaded once"],
    ], [3.2, 3.6, 4.0, 5.2], "compare", "Comparison of screening approaches", size=9.5)
    d.p("**Gap addressed.** The existing approaches either lack semantic matching or lack transparency. The proposed system combines a semantic score with an explicit weighted skill-overlap score, so that the recruiter can see both a holistic similarity and the specific required skills a candidate has or lacks. This is an application of established techniques to the recruitment domain; the project does not claim a new algorithm.")

    # ------------------------------------------------------------ 2.3
    d.h2("Feasibility Study")
    d.h3("Technical feasibility")
    d.p("Every component of the stack is mature, open-source and documented {cite:django, drf, postgres, pgvector, spacy, sklearndoc}. pgvector provides a vector column type, the cosine-distance operator and HNSW and IVFFlat indexes inside PostgreSQL {cite:pgvector, pgvectorpy}, so no separate vector database is required. Django 5.2 supports Python 3.12 {cite:djangodl}. The chosen embedding model has about 22 million parameters and produces a 384-dimensional vector {cite:allminilm}, which can be run on a CPU on the minimum hardware of the synopsis; the 16 GB RAM recommendation covers loading the model together with the application. A technical risk is parsing quality for unusual resume layouts (Sec. 2.5.5, risk R2).")
    d.h3("Economic feasibility")
    d.p("No licence fees are involved: all software is open source. The student’s own computer serves as development, test and demonstration environment. The only optional recurring costs are a hosting plan and a domain name for a public demonstration, which are not required for IGNOU evaluation. The notional labour cost is derived from the effort estimate in Sec. 2.5.2.")
    d.h3("Operational feasibility")
    d.p("The three user groups perform tasks they already do (uploading a resume, posting a job, reviewing applicants). The interface is a standard responsive web application and needs no training beyond brief on-screen guidance. The recruiter retains the decision; the system supplies a ranked, explained list, which fits existing hiring practice.")
    d.h3("Schedule feasibility")
    d.p("The critical path of the approved plan is 17 weeks (Sec. 2.5.4) within a six-month (about 26-week) project window, leaving roughly nine weeks of contingency. Function-point sizing (Sec. 2.5.2) indicates that the plan is ambitious for one developer, which is why scope-control measures are defined.")
    d.h3("Legal, ethical and social feasibility")
    d.p("Resumes contain personal data. In India, the processing of digital personal data is governed by the Digital Personal Data Protection Act, 2023 {cite:dpdp}. The design therefore (i) collects data only for the stated purpose, (ii) records the candidate’s consent at registration, (iii) lets a candidate delete a resume, and (iv) limits access by role. To limit discrimination risk, the text that is vectorised excludes the candidate’s name, contact details, photograph and demographic fields (Sec. 3.5.12), and the score is advisory. Testing will use synthetic or consented resumes only. These measures reduce, but do not remove, ethical risk (Sec. 8.1).")
    d.tbl(["Dimension", "Assessment", "Verdict"], [
        ["Technical", "Proven open-source stack; runs on minimum hardware; parsing quality is the main risk.", "Feasible"],
        ["Economic", "No licence cost; notional labour cost only.", "Feasible"],
        ["Operational", "Familiar workflows; recruiter remains decision maker.", "Feasible"],
        ["Schedule", "17-week critical path in a ~26-week window; sizing shows effort pressure.", "Feasible with scope control"],
        ["Legal / ethical", "Consent, purpose limitation, role-restricted access, synthetic test data, blind scoring text.", "Feasible with safeguards"],
    ], [3.0, 10.0, 3.0], "feasible", "Feasibility summary", size=9.5)

    # ------------------------------------------------------------ 2.4
    d.h2("Software Engineering Paradigm Applied")
    d.p("The synopsis (Section 9.10) selects an **iterative and incremental** methodology. This choice is retained and justified against the common alternatives {cite:pressman, sommerville}:")
    d.tbl(["Paradigm", "Strength", "Weakness for this project", "Decision"], [
        ["Waterfall", "Simple, document-driven.", "The ML components have uncertain quality; a late discovery that parsing or scoring is weak would be costly.", "Not chosen"],
        ["Prototyping only", "Early user feedback.", "Does not by itself give the disciplined documentation IGNOU requires.", "Used within increments (UI wireframes)"],
        ["Spiral", "Explicit risk analysis.", "Heavy for a single-developer academic project.", "Risk register adopted (Sec. 2.5.5)"],
        ["Iterative and incremental", "Delivers working modules in order of dependency; each increment is tested before the next begins.", "Requires disciplined integration.", "**Chosen**"],
    ], [3.0, 4.2, 6.0, 2.8], "paradigm", "Selection of the software-engineering paradigm", size=9.5)
    d.p("The project is built in four increments ({fig:paradigm}). Increment 1 delivers the foundational modules (authentication, resume parsing, job posting, and the skill-master part of administration, which parsing depends on). Increment 2 delivers the ML core (matching and recommendation), where early evaluation can reveal weaknesses. Increment 3 adds application tracking, reports and the remaining administration functions. Increment 4 integrates and tests the whole system and completes the documentation. Every increment passes through analysis, design, coding, unit testing and integration.")
    d.fig(DG + "paradigm.png", "paradigm", "Iterative and incremental development plan (increments mapped to the PERT activities)", 15.5)

    # ------------------------------------------------------------ 2.5
    d.h2("Project Planning and Scheduling")
    d.h3("Work breakdown")
    d.p("The nine activities of the synopsis’s PERT table (A–I) form the top level of the work breakdown structure ({tab:wbs}). Module 8 (Administration) has no activity of its own in the synopsis; this report allocates it to activities D and G, because the skill master is a prerequisite for resume parsing and the audit viewer and weight configuration depend on the application and scoring tables (Appendix A, item R-4).")
    d.tbl(["Activity", "Work package", "Principal deliverables", "Modules"], [
        ["A", "Requirement analysis and literature review", "SRS draft, literature notes, data-collection plan", "–"],
        ["B", "System design (DFD, ER, UI)", "Models, schema, wireframes, algorithm design, API design", "–"],
        ["C", "Database and environment setup", "Repository, virtual environment, PostgreSQL + pgvector, schema migrations, skill-master seed", "–"],
        ["D", "Authentication, resume parsing, job posting", "Working Modules 1, 2, 3 and skill-master CRUD of Module 8; unit tests", "1, 2, 3, 8 (part)"],
        ["E", "Matching and screening engine (ML)", "Embedding and TF-IDF services, scoring functions, ranking; unit tests", "4"],
        ["F", "Recommendation engine (ML)", "Recommendation service and views; unit tests", "5"],
        ["G", "Application tracking and reports", "Modules 6 and 7, audit viewer and weight configuration (Module 8, rest); unit tests", "6, 7, 8 (rest)"],
        ["H", "Integration and system testing", "Integration and system test reports; defect log; fixes", "All"],
        ["I", "Documentation and report preparation", "Final report, screen dumps, CD", "–"],
    ], [1.5, 5.0, 7.5, 2.0], "wbs", "Work breakdown structure", size=9.5)

    d.h3("Cost and effort estimation (function-point analysis)")
    d.p("IGNOU requires cost and effort estimation by function-point analysis or a similar method {cite:ignou}. The synopsis contains no such estimate, so one is prepared here using the function-point method of Albrecht and Gaffney {cite:albrecht} with the IFPUG counting rules {cite:ifpug}. The counts below are **planning estimates made at design time**; they will be recounted from the finished system.")
    d.tbl(["Type", "Items counted", "Complexity and weight", "Count × weight"], [
        ["External inputs (EI)", "Register; log in; edit profile; upload resume; edit parsed skills; create / edit job; close job; apply to job; update status; manage skill master; manage users; configure weights (12)", "Low = 3: 5 items (log in, close job, update status, manage users, configure weights)\nAverage = 4: 6 items\nHigh = 6: 1 item (upload resume with parsing)", "5×3 + 6×4 + 1×6 = 45"],
        ["External outputs (EO)", "Ranked shortlist; recommendation list; pipeline report; skill-gap report; audit-log report; recruiter dashboard; admin statistics; PDF/CSV export (8)", "High = 7: 2 items (ranked shortlist, recommendations)\nAverage = 5: 6 items", "2×7 + 6×5 = 44"],
        ["External inquiries (EQ)", "Search / browse jobs; job detail; own applications; parsed resume; candidate profile (recruiter view); application status; user list (7)", "Average = 4: 2 items\nLow = 3: 5 items", "2×4 + 5×3 = 23"],
        ["Internal logical files (ILF)", "User; candidate profile; recruiter + organisation; job + job skills; resume + resume skills; skill master; application; recommendation; audit log + configuration (9)", "Average = 10: 3 files\nLow = 7: 6 files", "3×10 + 6×7 = 72"],
        ["External interface files (EIF)", "Pre-trained embedding and spaCy model files (1)", "Low = 5", "1×5 = 5"],
        ["**Unadjusted function points (UFP)**", "", "", "**45 + 44 + 23 + 72 + 5 = 189**"],
    ], [3.0, 6.6, 4.4, 2.0], "fp_count", "Function-point count (design-time estimate)", size=9)
    d.p("The fourteen general system characteristics (GSC) are rated from 0 (no influence) to 5 (strong influence) in {tab:gsc}. The total degree of influence is TDI = 39, so the value adjustment factor is VAF = 0.65 + 0.01 × TDI = 1.04 and the adjusted size is AFP = UFP × VAF = 189 × 1.04 = 196.56 ≈ **197 function points**.")
    d.tbl(["No.", "General system characteristic", "Rating", "No.", "General system characteristic", "Rating"], [
        ["1", "Data communications", "4", "8", "On-line update", "3"],
        ["2", "Distributed data processing", "2", "9", "Complex processing", "4"],
        ["3", "Performance", "3", "10", "Reusability", "3"],
        ["4", "Heavily used configuration", "2", "11", "Installation ease", "2"],
        ["5", "Transaction rate", "2", "12", "Operational ease", "3"],
        ["6", "On-line data entry", "4", "13", "Multiple sites", "1"],
        ["7", "End-user efficiency", "3", "14", "Facilitate change", "3"],
        ["", "", "", "", "**Total degree of influence (TDI)**", "**39**"],
    ], [0.9, 5.2, 1.5, 0.9, 5.7, 1.8], "gsc", "General system characteristic ratings", size=9, align=["center", "left", "center", "center", "left", "center"])
    d.p("Effort follows from size and productivity. Because no measured productivity exists for this developer, three assumed productivity values are shown, and the productivity that the plan implicitly requires is computed ({tab:effort}). The IGNOU guidelines treat the project as six human-months per student {cite:ignou}; the synopsis schedule of 17 weeks corresponds to about 3.9 person-months (17 ÷ 4.35 weeks per month).")
    d.tbl(["Basis", "Productivity (FP / person-month)", "Effort (person-months)", "Remark"], [
        ["Assumed – low", "15", "197 ÷ 15 = 13.1", "Conservative; typical of new teams"],
        ["Assumed – medium", "25", "197 ÷ 25 = 7.9", "Moderate framework reuse"],
        ["Assumed – high", "35", "197 ÷ 35 = 5.6", "Heavy reuse of Django admin, DRF, pre-trained models"],
        ["Required by 6-month budget (IGNOU)", "197 ÷ 6 = 32.8", "6.0", "Only achievable with high reuse"],
        ["Required by 17-week plan (synopsis)", "197 ÷ 3.9 = 50.5", "3.9", "Very ambitious"],
    ], [4.4, 4.0, 3.6, 4.0], "effort", "Effort scenarios (productivity values are assumptions, not measurements)", size=9.5)
    d.callout("info", "Interpretation.", "The sizing shows that the 17-week critical path assumes high reuse of framework features (Django authentication and admin, DRF serialisers, a pre-trained embedding model). It also shows that little slack exists inside the plan, but about nine weeks of calendar contingency remain in the six-month window. To protect the objectives O1–O9, the following scope controls apply: (a) Module 8 uses Django admin for the skill master and user list; (b) recommendations use an exact cosine scan first, and the HNSW index is added only if timing requires it; (c) CSV export precedes PDF export; (d) the TF-IDF backend is built after the embedding backend. None of these removes an approved objective.")
    d.p("**Notional cost.** Notional development cost = effort (person-months) × loaded monthly rate. With the six-month IGNOU budget and an assumed rate of [[MONTHLY RATE IN ₹ – to be decided with the guide]], the notional labour cost is 6 × [[RATE]]. Software licence cost is zero; hardware is the student’s existing machine; hosting is optional.")

    d.h3("Gantt chart")
    d.p("{fig:gantt} shows the planned schedule with the durations and dependencies of the synopsis’s PERT table. Each activity starts when its predecessors finish. All dates are relative (weeks from the project start); no actual start or finish dates exist because no activity has begun. The chart is printed on the landscape page that follows the critical-path table.")

    d.h3("PERT / CPM network")
    d.p("The PERT network ({fig:pert}) is an activity-on-arrow diagram built from the same table {cite:pert, cpm}. Event times are computed by a forward pass (earliest time TE) and a backward pass (latest time TL). {tab:cpm} lists the activity-level times. Every activity has zero total float, so all nine activities lie on a critical path; activities F and G are parallel and equal in length, producing two critical paths of 17 weeks.")
    d.tbl(["Act.", "Description", "Predecessors", "Duration (wk)", "ES", "EF", "LS", "LF", "Float"], [
        ["A", "Requirement analysis and literature review", "–", "2.0", "0.0", "2.0", "0.0", "2.0", "0"],
        ["B", "System design (DFD, ER, UI)", "A", "2.0", "2.0", "4.0", "2.0", "4.0", "0"],
        ["C", "Database and environment setup", "B", "1.5", "4.0", "5.5", "4.0", "5.5", "0"],
        ["D", "Auth, resume parsing, job posting", "C", "3.0", "5.5", "8.5", "5.5", "8.5", "0"],
        ["E", "Matching and screening engine", "D", "3.0", "8.5", "11.5", "8.5", "11.5", "0"],
        ["F", "Recommendation engine", "E", "2.0", "11.5", "13.5", "11.5", "13.5", "0"],
        ["G", "Application tracking and reports", "E", "2.0", "11.5", "13.5", "11.5", "13.5", "0"],
        ["H", "Integration and system testing", "F, G", "2.0", "13.5", "15.5", "13.5", "15.5", "0"],
        ["I", "Documentation and report preparation", "H", "1.5", "15.5", "17.0", "15.5", "17.0", "0"],
    ], [1.0, 5.2, 2.0, 1.7, 1.1, 1.1, 1.1, 1.1, 1.2], "cpm", "Critical-path computation (ES/EF: forward pass; LS/LF: backward pass; float = LS − ES)", size=9, align=["center", "left", "center", "center", "center", "center", "center", "center", "center"])
    d.new_section(landscape=True)
    d.fig(DG + "gantt.png", "gantt", "Gantt chart of the planned project schedule (17 weeks, finish-to-start dependencies)", 24.0)
    d.fig(DG + "pert.png", "pert", "PERT / CPM network (activity-on-arrow) with earliest and latest event times", 23.0)
    d.new_section(landscape=False)
    d.h4("Reconciliation of the synopsis schedule")
    d.p("The synopsis states “approximately fourteen weeks” and draws a Gantt chart ending at week 14 in which tasks overlap (for example, Module 4 starts at week 6, before Modules 1–3 end at week 7). However, its PERT table lists finish-to-start predecessors whose durations add up to 17 weeks along the critical path. The two cannot both be correct. This report adopts the **dependency-consistent 17-week baseline**, because it follows the stated predecessors. A 14-week variant would be reachable only by fast-tracking (starting E before D completes, F and G before E completes), which raises integration risk. Either way, the plan fits inside the six-month window. The difference is recorded in Appendix A (item S-1) for the guide’s confirmation.")

    d.h3("Risk analysis")
    d.tbl(["ID", "Risk", "Prob.", "Impact", "Mitigation", "Contingency"], [
        ["R1", "Effort exceeds plan (sizing shows little slack in 17 weeks).", "H", "H", "Scope controls (Sec. 2.5.2); weekly progress check against {tab:cpm}.", "Use the ~9 weeks of window contingency; defer optional items."],
        ["R2", "Resume layouts defeat the parser (multi-column, tables, headers).", "H", "M", "Two extractors (pdfplumber, PyMuPDF); candidate reviews parsed data; skills editable.", "Manual correction path; document limitation."],
        ["R3", "Embedding model quality is lower than expected for resume text.", "M", "M", "Skill-overlap component; weights configurable; TF-IDF baseline; evaluation protocol (Sec. 5.7).", "Tune w_{1}, w_{2}; consider another sentence-transformers model of 384 dimensions."],
        ["R4", "Resumes longer than the model’s 256-word-piece default limit are truncated {cite:allminilm}.", "H", "M", "Chunk text into windows, embed each, average and re-normalise (Sec. 3.5.5).", "Embed section summaries only."],
        ["R5", "No ground-truth data for match quality.", "H", "M", "Build a small labelled set with human raters; report agreement, not just accuracy.", "State clearly that quality is evaluated on a small sample."],
        ["R6", "Personal-data and bias concerns.", "M", "H", "Synthetic/consented data; blind scoring text; human decision; audit log.", "Remove affected data; document the issue."],
        ["R7", "pgvector / PostgreSQL setup problems on the student’s OS.", "M", "M", "Setup scripted in Activity C; Ubuntu 24.04 as reference environment.", "Exact in-process cosine in NumPy (no index) as fallback."],
        ["R8", "Dependency or model download unavailable (network).", "L", "M", "Pin and cache wheels and model files locally.", "Offline install from cache."],
        ["R9", "Loss of work or code.", "L", "H", "Git with regular pushes to GitHub; database dumps.", "Restore from repository."],
        ["R10", "Guide approval or evaluation delays.", "M", "M", "Share design review early (this report).", "Proceed on approved scope; log suggestions."],
    ], [1.0, 4.6, 1.0, 1.2, 4.7, 3.5], "risks", "Risk register (H = high, M = medium, L = low)", size=8.5, align=["center", "left", "center", "center", "left", "left"])
