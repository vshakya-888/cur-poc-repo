def run(d):
    d.h2("Software Requirements Specification (SRS)")
    d.p("The SRS is organised according to the structure of IEEE Std 830-1998 {cite:ieee830} and its successor ISO/IEC/IEEE 29148:2018 {cite:iso29148}, as suggested by the IGNOU assessment guidelines {cite:ignou}. The eleven functional requirements FR-1 to FR-11 of the approved synopsis are preserved with their original numbers and are refined into numbered sub-requirements. Priorities follow the MoSCoW scheme: **M** (must), **S** (should), **C** (could).")

    d.h3("Introduction")
    d.h4("Purpose")
    d.p("This SRS specifies the externally visible behaviour, quality attributes and constraints of the **" + "Intelligent Resume Screening and Job Recommendation System" + "**. It is the basis for design (Chapter 3), test design (Chapter 5) and acceptance by the project guide.")
    d.h4("Scope")
    d.p("The software parses resumes, scores and ranks candidate–job pairs, recommends jobs, tracks applications, produces reports and administers the platform, as described in Sec. 1.5. The system is called “the system” in the requirements below.")
    d.h4("Definitions, acronyms and references")
    d.p("Definitions are given in the Glossary and the List of Abbreviations. The normative inputs are the approved synopsis, the IGNOU MCSP-232 guidelines {cite:ignou}, IEEE 830 {cite:ieee830} and ISO/IEC 25010 for quality characteristics {cite:iso25010}.")
    d.h4("Overview")
    d.p("Sec. 2.6.2 describes the product in context; Sec. 2.6.3 lists external interfaces; Sec. 2.6.4 and 2.6.5 give functional and non-functional requirements; Sec. 2.6.6 states data and design constraints. Traceability from objectives to tests is in Appendix B.")

    d.h3("Overall description")
    d.h4("Product perspective")
    d.p("The system is a self-contained, three-tier web application ({fig:three_tier} in Chapter 3). It depends on a PostgreSQL 16 server with the pgvector extension, a local file store for resume documents, and pre-trained NLP/embedding model files that are downloaded once and then used locally. It has no runtime dependency on third-party web services.")
    d.h4("Product functions")
    d.p("The eight modules of the synopsis are: (1) User Management and Authentication; (2) Resume Upload and Parsing; (3) Job Posting and Management; (4) Matching and Screening Engine; (5) Job Recommendation Engine; (6) Application Tracking; (7) Reports and Dashboard; (8) Administration. Their detailed specifications are in Sec. 3.6.")
    d.h4("User classes and characteristics")
    d.tbl(["User class", "Characteristics", "Technical expertise", "Privileges"], [
        ["Candidate", "Large, occasional users; browser on desktop or mobile.", "Low", "Own profile, own resumes, open jobs, own applications and recommendations."],
        ["Recruiter", "Regular users belonging to one organisation.", "Low–medium", "Own organisation’s jobs, their applicants, ranked lists, reports."],
        ["Administrator", "One or few trusted operators.", "Medium", "Skill master, users, weights, audit logs; no access to candidate passwords."],
    ], [2.6, 5.0, 2.6, 5.8], "userclass", "User classes", size=9.5)
    d.h4("Operating environment")
    d.p("Server: Ubuntu 24.04 LTS (reference) or Windows 11 (development), Python 3.12, PostgreSQL 16 with pgvector, Nginx and Gunicorn for deployment. Client: current versions of mainstream desktop and mobile browsers with JavaScript enabled.")
    d.h4("Design and implementation constraints")
    d.bl([
        "The technology stack is fixed by the approved synopsis (Sec. 1.7).",
        "Resume embeddings are stored as `VECTOR(384)`; therefore the embedding model must produce 384-dimensional vectors.",
        "The approved match-score formula (Sec. 3.5.8) shall not be changed.",
        "Obsolete tools (dBase, FoxPro, MS-Access, Visual Basic front end) are prohibited by the IGNOU guidelines and are not used.",
    ])
    d.h4("Assumptions and dependencies")
    d.p("The assumptions of Sec. 1.5.3 apply. Additionally: the skill master contains the skills that appear in the target job domain; resumes are text-based; and the pre-trained models remain available under their licences (all-MiniLM-L6-v2 is released under the Apache-2.0 licence {cite:allminilm}).")

    d.h3("External interface requirements")
    d.tbl(["Interface", "Requirement"], [
        ["User interface", "Responsive HTML5/Bootstrap 5 pages; consistent navigation by role; form validation messages; every status shown with text, not colour alone (Sec. 3.8)."],
        ["Hardware", "No special hardware. CPU inference is sufficient for the embedding model."],
        ["Software", "PostgreSQL 16 (psycopg driver), pgvector extension, spaCy language model, NLTK data (stop-words, WordNet), sentence-transformers model files, Nginx, Gunicorn."],
        ["Communication", "HTTPS (TLS) between browser and Nginx; Nginx to Gunicorn over a local socket; Django to PostgreSQL on a private network; REST/JSON over HTTPS for the API (Sec. 3.9)."],
        ["File system", "Resume files stored under a media directory outside the web root with generated names."],
    ], [3.2, 12.8], "interfaces", "External interface requirements", size=9.5)

    d.h3("Functional requirements")
    d.p("{tab:fr_m1} to {tab:fr_m8} give the functional requirements by module. The column “Syn.” gives the FR number of the approved synopsis from which each sub-requirement is derived.")
    W = [1.4, 9.4, 1.0, 1.4, 2.8]
    H = ["ID", "The system shall …", "Pri.", "Syn.", "Use case"]
    d.tbl(H, [
        ["FR-1.1", "allow a visitor to register as a Candidate or a Recruiter by providing full name, e-mail, password and role; Administrator accounts shall be created only by an administrator or a management command.", "M", "FR-1", "UC-01"],
        ["FR-1.2", "reject registration when the e-mail address already exists or any mandatory field is invalid.", "M", "FR-1", "UC-01"],
        ["FR-1.3", "enforce a password policy (minimum length, not entirely numeric, not a commonly used password, not similar to user attributes).", "M", "FR-1", "UC-01"],
        ["FR-1.4", "authenticate users by e-mail and password, create a session on success, and allow logout; sessions shall expire after inactivity.", "M", "FR-1", "UC-02"],
        ["FR-1.5", "store passwords only as salted hashes.", "M", "FR-1", "UC-01, UC-02"],
        ["FR-1.6", "check the user’s role on every request and deny access to resources outside that role with an HTTP 403 response (or a redirect to login when unauthenticated).", "M", "FR-1", "All"],
        ["FR-1.7", "capture, for a Recruiter, the organisation (choose existing or create new) and designation.", "M", "FR-1", "UC-01"],
    ], W, "fr_m1", "Module 1 – User Management and Authentication", size=9, align=["left", "left", "center", "center", "left"])
    d.tbl(H, [
        ["FR-2.1", "allow a Candidate to create and edit a profile: phone, location, headline, total experience, education level.", "M", "FR-2", "UC-03"],
        ["FR-2.2", "accept resume upload in PDF or DOCX format only, verify the file type by extension and by file signature, and reject files above a configurable size limit.", "M", "FR-2", "UC-04"],
        ["FR-2.3", "allow a Candidate to keep several resumes; the most recently uploaded resume is the active resume used for recommendations, and any own resume may be chosen when applying.", "S", "FR-2", "UC-04"],
        ["FR-2.4", "store the original file outside the public web root under a generated unique name.", "M", "FR-2", "UC-04"],
        ["FR-3.1", "extract the plain text of a text-based PDF or DOCX resume; if no text can be extracted, report the failure and store nothing.", "M", "FR-3", "UC-05"],
        ["FR-3.2", "extract contact details (e-mail, phone number) and a probable name from the resume.", "M", "FR-3", "UC-05"],
        ["FR-3.3", "extract education qualifications.", "M", "FR-3", "UC-05"],
        ["FR-3.4", "compute total professional experience in years from the date ranges found in the resume, counting overlapping periods once.", "M", "FR-3", "UC-05"],
        ["FR-3.5", "extract skills by matching resume text against the skill master and its aliases and link them to the resume.", "M", "FR-3", "UC-05"],
        ["FR-3.6", "show the parsed summary to the Candidate and allow removal of wrong skills and addition of skills from the skill master before saving.", "S", "FR-3", "UC-06"],
        ["FR-3.7", "compute and store a 384-dimensional embedding of the resume text.", "M", "FR-3", "UC-05"],
    ], W, "fr_m2", "Module 2 – Resume Upload and Parsing (FR-2, FR-3)", size=9, align=["left", "left", "center", "center", "left"])
    d.tbl(H, [
        ["FR-4.1", "allow a Recruiter to create a job with title, description, minimum experience, location and employment type (full-time, part-time, intern); a new job has status open.", "M", "FR-4", "UC-12"],
        ["FR-4.2", "allow a Recruiter to attach one or more required skills to a job, each with an importance weight greater than 0 and not more than 1.", "M", "FR-4", "UC-12"],
        ["FR-4.3", "allow a Recruiter to edit a job and to close it; a closed job accepts no new applications and is not recommended.", "M", "FR-4", "UC-12"],
        ["FR-4.4", "compute and store a 384-dimensional embedding of the job text whenever the description or title changes.", "M", "FR-4", "UC-12"],
        ["FR-4.5", "allow a Recruiter to modify only jobs that he or she posted.", "M", "FR-4", "UC-12"],
        ["FR-4.6", "allow a Candidate to browse and search open jobs by keyword, location, employment type and minimum experience.", "S", "FR-4", "UC-07"],
    ], W, "fr_m3", "Module 3 – Job Posting and Management (FR-4)", size=9, align=["left", "left", "center", "center", "left"])
    d.tbl(H, [
        ["FR-5.1", "compute a match score between a resume and a job as 100 × (w_{1} × cosine_similarity + w_{2} × weighted_skill_overlap), with w_{1} + w_{2} = 1 (Sec. 3.5.8).", "M", "FR-5", "UC-11"],
        ["FR-5.2", "store the semantic and skill components together with the composite score so that the score can be explained.", "M", "FR-5", "UC-11"],
        ["FR-5.3", "return the same score for the same resume, job, model version and weights.", "M", "FR-5", "UC-11"],
        ["FR-5.4", "recompute stored scores when a job’s text or skills, a resume, or the weights change (on demand by the Recruiter or Administrator).", "S", "FR-5", "UC-11"],
        ["FR-6.1", "produce, for a job, a ranked list of its applicants in descending score; ties shall be broken deterministically.", "M", "FR-6", "UC-13"],
        ["FR-6.2", "show for each ranked applicant the matched and the missing required skills.", "S", "FR-6", "UC-13"],
        ["FR-6.3", "flag whether the candidate’s experience meets the job’s minimum experience; this flag is informational and is not part of the score.", "S", "FR-6", "UC-13"],
    ], W, "fr_m4", "Module 4 – Matching and Screening Engine (FR-5, FR-6)", size=9, align=["left", "left", "center", "center", "left"])
    d.tbl(H, [
        ["FR-7.1", "list open jobs for a Candidate in descending order of match score computed from the Candidate’s active resume.", "M", "FR-7", "UC-08"],
        ["FR-7.2", "exclude closed jobs and jobs to which the Candidate has already applied.", "M", "FR-7", "UC-08"],
        ["FR-7.3", "when no resume exists, recommend on the basis of the profile (headline, education, skills if any) and say so.", "S", "FR-7", "UC-08"],
        ["FR-7.4", "persist recommendations with the score and generation time.", "M", "FR-7", "UC-08"],
        ["FR-7.5", "refresh recommendations when a new active resume is saved or a relevant new job is opened.", "S", "FR-7", "UC-08"],
    ], W, "fr_m5", "Module 5 – Job Recommendation Engine (FR-7)", size=9, align=["left", "left", "center", "center", "left"])
    d.tbl(H, [
        ["FR-8.1", "allow a Candidate to apply to an open job with a chosen resume; at most one application per Candidate and job; the match score is computed and stored at application time.", "M", "FR-8", "UC-09"],
        ["FR-8.2", "let a Candidate view all own applications and their current status.", "M", "FR-8", "UC-10"],
        ["FR-9.1", "allow the job’s Recruiter to change the status of an application: applied → shortlisted, rejected; shortlisted → interview, rejected; interview → rejected ({fig:state_app}).", "M", "FR-9", "UC-15"],
        ["FR-9.2", "reject status changes by anyone except the job’s Recruiter, and record each change (who, when, old, new) in the audit log.", "M", "FR-9", "UC-15"],
    ], W, "fr_m6", "Module 6 – Application Tracking (FR-8, FR-9)", size=9, align=["left", "left", "center", "center", "left"])
    d.tbl(H, [
        ["FR-11.1", "generate the ranked shortlist report for a job, with scores.", "M", "FR-11", "UC-13, UC-16"],
        ["FR-11.2", "generate the application status / pipeline report with counts per status.", "M", "FR-11", "UC-16"],
        ["FR-11.3", "generate the skill-gap report: skills required by a job but missing among its applicants, with counts.", "S", "FR-11", "UC-16"],
        ["FR-11.4", "export reports to PDF and CSV.", "S", "FR-11", "UC-17"],
        ["FR-11.5", "generate the personalised recommendation list report for a Candidate.", "M", "FR-11", "UC-08"],
        ["FR-11.6", "show a recruiter dashboard with counts of open jobs, applications and status distribution.", "S", "FR-11", "UC-16"],
    ], W, "fr_m7", "Module 7 – Reports and Dashboard (FR-11)", size=9, align=["left", "left", "center", "center", "left"])
    d.tbl(H, [
        ["FR-10.1", "let an Administrator create, edit, deactivate and delete skills (name, category, aliases) in the skill master.", "M", "FR-10", "UC-18"],
        ["FR-10.2", "let an Administrator list users, deactivate and reactivate accounts, and change a user’s role.", "M", "FR-10", "UC-19"],
        ["FR-10.3", "let an Administrator configure the scoring weights w_{1} and w_{2} subject to w_{1} ≥ 0, w_{2} ≥ 0 and w_{1} + w_{2} = 1.", "M", "FR-10", "UC-20"],
        ["FR-10.4", "let an Administrator view and filter the audit log by user, action and date.", "M", "FR-10", "UC-21"],
        ["FR-10.5", "make the audit log append-only: no user interface function shall edit or delete an entry.", "M", "FR-10", "UC-21"],
    ], W, "fr_m8", "Module 8 – Administration (FR-10)", size=9, align=["left", "left", "center", "center", "left"])

    d.h3("Non-functional requirements")
    d.p("The five non-functional requirements of the synopsis (performance, security, usability, maintainability and scalability, reliability) are specified measurably in {tab:nfr}. Numeric thresholds marked “proposed” are **targets** chosen at design time for the reference machine of Sec. 1.7; they must be confirmed with the guide and measured in the system tests (Sec. 5.6). Quality characteristics follow ISO/IEC 25010 {cite:iso25010}.")
    d.tbl(["ID", "Quality", "Requirement (measure)", "Verification"], [
        ["NFR-1", "Performance", "Scoring and ranking all applicants of one job (a few hundred resumes) completes within a few seconds (synopsis). Proposed target: ≤ 5 s for 500 applicants, because embeddings are precomputed.", "TC-SYS-P1"],
        ["NFR-2", "Performance", "Proposed target: a typical two-page resume is uploaded, parsed and embedded in ≤ 15 s on the reference machine.", "TC-SYS-P2"],
        ["NFR-3", "Performance", "Proposed target: recommendation list for one candidate over 1,000 open jobs in ≤ 3 s.", "TC-SYS-P3"],
        ["NFR-4", "Security", "Passwords stored as salted hashes; RBAC on every request; protection against CSRF, SQL injection and XSS (synopsis).", "TC-SEC-01…10"],
        ["NFR-5", "Security", "All traffic over HTTPS; session and CSRF cookies marked Secure and HttpOnly; uploaded files validated for type and size.", "TC-SEC-06, 08, 09"],
        ["NFR-6", "Usability", "Interface is responsive (usable from 360 px to desktop widths) and understandable without training; errors give corrective advice.", "TC-SYS-U1, U2"],
        ["NFR-7", "Maintainability", "Layered, modular code; scoring rules and models replaceable behind interfaces (SimilarityBackend); coding standard PEP 8 / PEP 257 {cite:pep8, pep257}; every module has automated tests.", "Code review; coverage report"],
        ["NFR-8", "Scalability", "Vector search uses an index (HNSW) when the number of jobs grows; no design decision prevents horizontal scaling of the stateless application tier.", "Design review"],
        ["NFR-9", "Reliability", "Match scores are deterministic and reproducible for the same inputs (synopsis).", "TC-UNIT-M4-05; TC-SYS-R1"],
        ["NFR-10", "Reliability", "Resume persistence is atomic: a failure leaves no partial resume or skill rows.", "TC-INT-03"],
        ["NFR-11", "Portability", "Runs on Ubuntu 24.04 LTS and Windows 11 development environments.", "TC-SYS-C1"],
        ["NFR-12", "Privacy / compliance", "Personal data collected only for stated purposes; deletion of a resume removes its file, text, vector and skill links; test data are synthetic or consented.", "TC-SYS-PR1"],
        ["NFR-13", "Auditability", "Every administrative action and status change is logged with user, time and details.", "TC-INT-07"],
    ], [1.4, 2.4, 9.6, 2.6], "nfr", "Non-functional requirements", size=9)

    d.h3("Data requirements and design constraints")
    d.p("The logical data requirements are the entities and relationships of the approved ER model (Sec. 2.7.9), refined in Sec. 3.4. Reference data (the skill master) must be loaded before resumes are parsed. Embeddings are derived data: they must be recomputed if the embedding model or the pre-processing pipeline changes, so the model identifier is stored in the system configuration. Design constraints are those listed in Sec. 2.6.2.")
    d.h3("Requirement priorities and change control")
    d.p("Requirements marked M are mandatory for acceptance; S requirements are expected unless time forces de-scoping (Sec. 2.5.2); C requirements are optional. Any change to an approved requirement or to the approved scoring formula must be agreed with the guide and recorded in Appendix A.")
