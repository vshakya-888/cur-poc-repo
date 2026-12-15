DG = "/agent/repos/cur-poc-repo/mcsp232-report/diagrams/"


def table_spec(d, key, name, rows, note=None):
    d.tbl(["Column", "Data type", "Key / constraint", "Description"], rows, [3.3, 3.2, 4.6, 4.9], key, name, size=8.8)
    if note:
        d.p(note, size=10.5)


def run(d):
    d.chapter("System Design")
    d.p("This chapter turns the analysis of Chapter 2 into a design that can be implemented directly: architecture, modules, database, algorithms, input/output and user-interface design. It describes the **proposed design**; the implementation status of each part is stated in Sec. 1.9 and Chapter 4.")

    d.h2("Design Goals and Principles")
    d.tbl(["Goal", "Design principle", "Where applied"], [
        ["Maintainability, replaceable ML components", "Layered architecture; the ML layer is reached only through service interfaces (Strategy pattern); no ML code in views or templates.", "Sec. 3.2, 3.3"],
        ["Determinism and reproducibility", "Frozen model versions and TF-IDF vocabulary; pure scoring functions; stored component scores; deterministic tie-breaks.", "Sec. 3.5"],
        ["Explainability", "The composite score is a visible weighted sum of two interpretable components; matched and missing skills are reported.", "Sec. 3.5.7–3.5.9"],
        ["Data integrity", "All integrity rules enforced in the database (keys, checks, composite foreign key) and again in the application.", "Sec. 3.4"],
        ["Security by design", "Least privilege (roles, database grants), validation at every boundary, no secrets in code.", "Chapter 6"],
        ["Efficiency", "Embeddings computed once and stored; vector index for job search; exact computation only where the data volume is small.", "Sec. 3.5.11"],
        ["Fairness and privacy", "Scored text excludes identity and demographic fields; the score is advisory; personal data minimised.", "Sec. 3.5.12, Chapter 6"],
    ], [4.2, 8.6, 3.2], "goals", "Design goals and principles", size=9.5)

    d.h2("System Architecture")
    d.h3("Logical (layered) architecture")
    d.p("The system is organised in four layers ({fig:arch_layered}), as in Section 7.5 of the synopsis. The presentation layer is the browser interface. The application layer (Django with Django REST Framework) holds the services of Modules 1, 3, 6, 7 and 8 and orchestrates the others. The ML/intelligence layer holds the resume parser, the vectoriser, the matching and scoring engine and the recommender, and runs inside the application process. The data layer holds the relational tables and vectors in PostgreSQL and the resume files in a file store.")
    d.fig(DG + "arch_layered.png", "arch_layered", "Layered system architecture", 14.2)
    d.h3("Three-tier deployment architecture")
    d.p("As specified in Section 10 of the synopsis, the system is deployed as a three-tier web application ({fig:three_tier}). Tier 1 is the client browser. Tier 2 is the application server: Nginx {cite:nginx} terminates TLS, serves static files, limits request size and forwards requests to Gunicorn {cite:gunicorn}, which runs the Django application and the ML services. Tier 3 is the data tier: PostgreSQL with pgvector and the resume file store, reachable only from the application tier over a private network.")
    d.new_section(landscape=True)
    d.fig(DG + "arch_three_tier.png", "three_tier", "Three-tier network and deployment architecture", 23.0)
    d.new_section(landscape=False)
    d.h3("Technology mapping and deployment notes")
    d.tbl(["Concern", "Design decision"], [
        ["Request routing", "Nginx forwards `/` to Gunicorn; `/static/` is served directly; resume files are never served directly – downloads go through an authorised Django view."],
        ["Concurrency", "Gunicorn workers: initial value (2 × CPU cores) + 1 as suggested in the Gunicorn documentation {cite:gunicorn}, reduced if memory is limited, because each worker loads the sentence-embedding model. Models are loaded lazily once per worker and cached in a module-level singleton."],
        ["Resume parsing latency", "Parsing and embedding run synchronously inside the upload request (a few seconds per resume). A task queue is a documented future enhancement (Sec. 8.2) and is not required by the synopsis."],
        ["Configuration", "Secrets (secret key, database password) are read from environment variables; `DEBUG` is off in deployment; `ALLOWED_HOSTS` is set."],
        ["Database access", "A dedicated PostgreSQL role for the application with least privilege (Sec. 6.6); a separate role for reporting with read-only access to views."],
        ["Backups", "Periodic `pg_dump` plus a copy of the resume file directory."],
    ], [3.6, 12.4], "deploy", "Deployment decisions", size=9.5)

    d.h2("Modularisation Details")
    d.p("The eight modules of the synopsis map onto Django applications as shown in {tab:modmap}. Shared code is kept in two support packages: `core` (embedding service, text utilities, permissions, validators) and `skills` (the skill master, used by Modules 2, 3, 4, 5, 7 and 8). Dependencies point downwards only: views depend on services, services on models and on `core`; no application imports a view of another application.")
    d.tbl(["Module", "Django app / package", "Principal classes and files", "Tables owned"], [
        ["1  User Management and Authentication", "`accounts`", "User, CandidateProfile, Recruiter, Organization models; registration and login views; `permissions.py` (RBAC classes)", "app_user, candidate_profile, recruiter, organization"],
        ["2  Resume Upload and Parsing", "`resumes`", "Resume, ResumeSkill; `parser.py` (ResumeParser), `skill_extractor.py`, `experience.py`, upload views and serialiser", "resume, resume_skill"],
        ["3  Job Posting and Management", "`jobs`", "Job, JobSkill; job forms and views; search filter", "job, job_skill"],
        ["4  Matching and Screening Engine", "`matching`", "MatchingEngine, scoring functions, ranking; `backends.py` (SimilarityBackend, EmbeddingBackend, TfidfBackend)", "– (writes scores into application)"],
        ["5  Job Recommendation Engine", "`recommendations`", "RecommendationEngine; Recommendation model; views", "recommendation"],
        ["6  Application Tracking", "`applications`", "Application model; ApplicationService; status state machine; views", "application"],
        ["7  Reports and Dashboard", "`reports`", "ReportService; PDF/CSV exporters; database views; dashboard views", "– (reads views)"],
        ["8  Administration", "`administration`", "AuditLog, SystemConfig; admin console; audit middleware / helper", "audit_log, system_config"],
        ["Shared", "`skills`, `core`", "Skill model and master data; EmbeddingService, text normalisation, validators, mixins", "skill, job_skill (via jobs), resume_skill (via resumes)"],
    ], [3.5, 2.6, 6.6, 3.3], "modmap", "Mapping of modules to implementation packages", size=8.8)
    d.p("**Project layout:**")
    d.code("""
irsjr/                       # Django project (settings, urls, wsgi)
  settings/ base.py  production.py
accounts/    models.py  views.py  serializers.py  permissions.py  forms.py  tests/
resumes/     models.py  parser.py  skill_extractor.py  experience.py  views.py  tests/
jobs/        models.py  views.py  forms.py  filters.py  tests/
skills/      models.py  admin.py  fixtures/
matching/    backends.py  scoring.py  ranking.py  services.py  tests/
recommendations/  models.py  services.py  views.py  tests/
applications/     models.py  state_machine.py  services.py  views.py  tests/
reports/     services.py  exporters.py  views.py  sql/views.sql  tests/
administration/   models.py  views.py  audit.py  tests/
core/        embeddings.py  text.py  validators.py  mixins.py
templates/   static/   media/ (outside web root in deployment)
deploy/      nginx.conf  gunicorn.conf.py  schema.sql
""")

    # ------------------------------------------------------------ DB
    d.h2("Database Design")
    d.h3("Design conventions")
    d.bl([
        "The database is relational and normalised to Third Normal Form (Sec. 3.4.5) {cite:codd, elmasri}.",
        "Logical entity names are those of the approved synopsis. The physical name of USER is `app_user`, because `user` is a reserved word in PostgreSQL; the other tables use the lower-case entity name.",
        "Surrogate integer keys (`SERIAL` as in the synopsis; Django creates equivalent identity columns) are used for entities; associative tables use composite primary keys.",
        "TIMESTAMP columns are implemented as `TIMESTAMP WITH TIME ZONE` because Django stores aware datetimes when `USE_TZ = True`.",
        "A star (*) in a table below marks a refinement of the approved schema (Appendix A, {tab:refine}).",
        "Django’s authentication framework adds framework columns to `app_user` (`last_login`, `is_staff`, `is_superuser`) and its own permission and group tables; they are not domain data and are omitted from the diagrams.",
    ])
    d.h3("Physical ER diagram")
    d.new_section(landscape=True)
    d.fig(DG + "er_physical.png", "er_physical", "Physical ER diagram with keys and cardinalities (* = refinement of the approved schema)", 24.2)
    d.new_section(landscape=False)
    d.h3("Table structures")
    d.p("The structures below reproduce the approved synopsis tables and add the constraints that the synopsis left implicit. “PK” is primary key, “FK” foreign key, “UQ” unique, “NN” not null.")
    table_spec(d, "t_user", "Structure of table USER (physical name app_user)", [
        ["user_id", "SERIAL", "PK", "Unique identifier of the user."],
        ["full_name", "VARCHAR(100)", "NN", "Display name."],
        ["email", "VARCHAR(120)", "UQ, NN", "Login identifier; stored in lower case."],
        ["password_hash", "VARCHAR(255)", "NN", "Salted hash produced by Django (never the password)."],
        ["role", "VARCHAR(15)", "NN, CHECK in (candidate, recruiter, admin)", "Role used by RBAC."],
        ["is_active *", "BOOLEAN", "NN, DEFAULT TRUE", "Allows an administrator to deactivate an account (FR-10.2)."],
        ["created_at", "TIMESTAMPTZ", "NN, DEFAULT now()", "Registration time."],
    ])
    table_spec(d, "t_cand", "Structure of table CANDIDATE_PROFILE", [
        ["candidate_id", "SERIAL", "PK", "Identifier of the candidate profile."],
        ["user_id", "INT", "FK → app_user, UQ, NN, ON DELETE CASCADE", "Owning user (one profile per user)."],
        ["phone", "VARCHAR(15)", "", "Contact number (validated pattern)."],
        ["location", "VARCHAR(100)", "", "City / region."],
        ["headline", "VARCHAR(150)", "", "One-line professional headline."],
        ["total_experience", "DECIMAL(4,1)", "CHECK ≥ 0", "Declared experience in years."],
        ["education_level", "VARCHAR(50)", "", "Highest education level."],
    ])
    table_spec(d, "t_rec", "Structure of tables RECRUITER and ORGANIZATION", [
        ["recruiter_id", "SERIAL", "PK (RECRUITER)", "Identifier of the recruiter."],
        ["user_id", "INT", "FK → app_user, UQ, NN, CASCADE", "Owning user."],
        ["org_id", "INT", "FK → organization, NN, RESTRICT", "Employer of the recruiter."],
        ["designation", "VARCHAR(80)", "", "Job title of the recruiter."],
        ["org_id", "SERIAL", "PK (ORGANIZATION)", "Identifier of the organisation."],
        ["org_name", "VARCHAR(120)", "NN", "Legal / trading name."],
        ["industry", "VARCHAR(80)", "", "Industry sector."],
        ["location", "VARCHAR(100)", "", "Head-office city."],
    ])
    table_spec(d, "t_job", "Structure of table JOB", [
        ["job_id", "SERIAL", "PK", "Identifier of the job."],
        ["recruiter_id", "INT", "FK → recruiter, NN, RESTRICT", "Recruiter who posted the job."],
        ["title", "VARCHAR(120)", "NN", "Job title."],
        ["description", "TEXT", "NN", "Full description (used for the embedding)."],
        ["min_experience", "DECIMAL(4,1)", "CHECK ≥ 0", "Minimum experience in years."],
        ["location", "VARCHAR(100)", "", "Job location."],
        ["employment_type", "VARCHAR(30)", "CHECK in (full-time, part-time, intern)", "Type of employment."],
        ["status", "VARCHAR(15)", "NN, DEFAULT 'open', CHECK in (open, closed)", "Lifecycle state."],
        ["posted_date", "TIMESTAMPTZ", "NN, DEFAULT now()", "Posting time."],
        ["embedding *", "VECTOR(384)", "", "Job embedding (needed to compute cosine similarity)."],
    ])
    table_spec(d, "t_resume", "Structure of table RESUME", [
        ["resume_id", "SERIAL", "PK", "Identifier of the resume."],
        ["candidate_id", "INT", "FK → candidate_profile, NN, CASCADE; UQ (resume_id, candidate_id)", "Owner of the resume."],
        ["file_path", "VARCHAR(255)", "NN", "Path of the stored original file (relative to media root)."],
        ["parsed_text", "TEXT", "", "Plain text extracted from the file."],
        ["embedding", "VECTOR(384)", "pgvector", "Resume embedding (unit length)."],
        ["total_experience", "DECIMAL(4,1)", "CHECK ≥ 0", "Parsed total experience in years."],
        ["uploaded_at", "TIMESTAMPTZ", "NN, DEFAULT now()", "Upload time; the latest upload is the active resume."],
    ])
    table_spec(d, "t_skill", "Structure of tables SKILL, JOB_SKILL and RESUME_SKILL", [
        ["skill_id", "SERIAL", "PK (SKILL)", "Identifier of the skill."],
        ["skill_name", "VARCHAR(80)", "NN; UQ, also unique ignoring case", "Canonical skill name."],
        ["category", "VARCHAR(50)", "", "Group, e.g. programming language, database, framework."],
        ["aliases *", "TEXT[]", "NN, DEFAULT empty array", "Synonyms and abbreviations (e.g. “ML” for machine learning)."],
        ["job_id, skill_id", "INT, INT", "Composite PK (JOB_SKILL); FK → job (CASCADE), FK → skill (RESTRICT)", "A skill required by a job."],
        ["weight", "DECIMAL(3,2)", "NN, CHECK 0 < weight ≤ 1", "Importance of the skill for the job."],
        ["resume_id, skill_id", "INT, INT", "Composite PK (RESUME_SKILL); FK → resume (CASCADE), FK → skill (RESTRICT)", "A skill found in a resume."],
        ["proficiency", "VARCHAR(20)", "CHECK in (beginner, intermediate, expert)", "Proficiency label; displayed, not used in the baseline score."],
    ])
    table_spec(d, "t_app", "Structure of tables APPLICATION and RECOMMENDATION", [
        ["application_id", "SERIAL", "PK (APPLICATION)", "Identifier of the application."],
        ["job_id", "INT", "FK → job, NN, CASCADE", "Job applied for."],
        ["candidate_id", "INT", "FK → candidate_profile, NN, CASCADE", "Applicant."],
        ["resume_id", "INT", "Composite FK (resume_id, candidate_id) → resume, ON DELETE SET NULL (resume_id)", "Resume submitted; must belong to the applicant."],
        ["match_score", "DECIMAL(5,2)", "CHECK between 0 and 100", "Composite score at application time."],
        ["semantic_score *", "DECIMAL(5,4)", "CHECK between 0 and 1", "Cosine component."],
        ["skill_score *", "DECIMAL(5,4)", "CHECK between 0 and 1", "Weighted skill-overlap component."],
        ["status", "VARCHAR(20)", "NN, DEFAULT 'applied', CHECK in (applied, shortlisted, interview *, rejected)", "Workflow state; “interview” is added to match FR-9."],
        ["applied_at", "TIMESTAMPTZ", "NN, DEFAULT now()", "Application time. UQ (job_id, candidate_id)."],
        ["recommendation_id", "SERIAL", "PK (RECOMMENDATION)", "Identifier of the recommendation."],
        ["candidate_id, job_id", "INT, INT", "FKs (CASCADE); UQ (candidate_id, job_id)", "The candidate and the recommended job."],
        ["score", "DECIMAL(5,2)", "NN, CHECK between 0 and 100", "Composite score of the pair."],
        ["generated_at", "TIMESTAMPTZ", "NN, DEFAULT now()", "Time of generation."],
    ])
    table_spec(d, "t_admin", "Structure of tables AUDIT_LOG * and SYSTEM_CONFIG * (added for Module 8)", [
        ["log_id", "BIGSERIAL", "PK (AUDIT_LOG)", "Identifier of the log entry."],
        ["user_id", "INT", "FK → app_user, ON DELETE SET NULL", "Acting user (null for anonymous events)."],
        ["action", "VARCHAR(50)", "NN", "Action name, e.g. login_failed, status_change, weights_changed."],
        ["entity_type, entity_id", "VARCHAR(50), INT", "", "Affected record."],
        ["details", "JSONB", "", "Old / new values and context."],
        ["ip_address", "INET", "", "Client address."],
        ["created_at", "TIMESTAMPTZ", "NN, DEFAULT now()", "Time of the event; the table is append-only."],
        ["config_key", "VARCHAR(50)", "PK (SYSTEM_CONFIG)", "Key, e.g. w1, embedding_model, similarity_backend, max_upload_mb."],
        ["config_value", "VARCHAR(255)", "NN", "Value as text."],
        ["updated_by", "INT", "FK → app_user, ON DELETE SET NULL", "Administrator who last changed the value."],
        ["updated_at", "TIMESTAMPTZ", "NN, DEFAULT now()", "Time of the last change."],
    ], note="Only the weight w_{1} is stored; w_{2} is always computed as 1 − w_{1}, so the constraint w_{1} + w_{2} = 1 cannot be violated.")

    d.h3("Data integrity and constraints")
    d.tbl(["Integrity type", "Rules and mechanism"], [
        ["Entity integrity", "Every table has a primary key (surrogate or composite) that is NOT NULL and unique. Alternate keys: `app_user.email`, `skill.skill_name` (unique ignoring case), `(job_id, candidate_id)` in application, `(candidate_id, job_id)` in recommendation, `user_id` in candidate_profile and recruiter."],
        ["Referential integrity", "Foreign keys as in the table specifications. Deletion rules: deleting a user cascades to the profile and, through it, to the resumes, applications and recommendations; an organisation or recruiter that still owns jobs cannot be deleted (RESTRICT); a skill in use cannot be deleted (RESTRICT; deactivate instead); deleting a resume keeps the application but sets its resume reference to NULL (right to erasure without losing the hiring record)."],
        ["Domain (value) integrity", "CHECK constraints on role, status, employment_type, proficiency, weight (0 < w ≤ 1), scores (0–100 and 0–1), experience (≥ 0). Column types and lengths as specified."],
        ["Business-rule integrity", "A resume used in an application must belong to the applicant (composite foreign key). Only open jobs accept applications (enforced in the service and re-checked in a transaction). Status transitions follow the state machine (service layer). w_{1} + w_{2} = 1 by construction. The audit log has no UPDATE or DELETE privilege for the application role."],
        ["User-defined / dependent", "Email stored lower-case; phone matches a pattern; at least one required skill per open job (application rule)."],
    ], [3.4, 12.6], "integrity", "Data integrity and constraints", size=9.3)

    d.h3("Normalisation to Third Normal Form")
    d.p("Normalisation removes redundancy and update anomalies {cite:codd, elmasri}. The reasoning is illustrated with the resume data, which in a first, flat design would be kept as one record:")
    d.code("""
UNF   RESUME_FLAT(resume_id, candidate_name, candidate_email, candidate_phone,
                  file_path, parsed_text, skills_list, proficiency_list, job_title_applied, recruiter_name, org_name)
""")
    d.tbl(["Step", "Problem found", "Decomposition"], [
        ["1NF", "`skills_list` and `proficiency_list` hold repeating groups (several values in one column).", "Move each skill to its own row: RESUME_SKILL(resume_id, skill_name, proficiency)."],
        ["2NF", "In RESUME_SKILL(resume_id, skill_name, proficiency) the key is (resume_id, skill_name); attributes of the skill itself (category) depend on skill_name alone – a partial dependency – and the skill name is repeated for every resume.", "Create SKILL(skill_id, skill_name, category, aliases); RESUME_SKILL(resume_id, skill_id, proficiency)."],
        ["3NF", "candidate_name, email and phone depend on the candidate, not on the resume (resume_id → candidate_id → name): a transitive dependency. Likewise job → recruiter → organisation.", "Separate USER, CANDIDATE_PROFILE, RECRUITER, ORGANIZATION; RESUME and JOB keep only foreign keys."],
    ], [1.6, 8.0, 6.4], "normsteps", "Normalisation of the resume data (UNF → 3NF)", size=9.3)
    d.p("{tab:fds} lists the functional dependencies of the final tables. In each, every non-key attribute depends on the whole key and on nothing but the key, so all tables are in 3NF (and, with the exception of APPLICATION, in BCNF).")
    d.tbl(["Table", "Key", "Functional dependencies (non-trivial)", "Normal form"], [
        ["app_user", "user_id", "user_id → all attributes; email → user_id", "BCNF"],
        ["candidate_profile", "candidate_id", "candidate_id → all; user_id → candidate_id", "BCNF"],
        ["organization", "org_id", "org_id → org_name, industry, location", "BCNF"],
        ["recruiter", "recruiter_id", "recruiter_id → user_id, org_id, designation; user_id → recruiter_id", "BCNF"],
        ["job", "job_id", "job_id → recruiter_id, title, description, …, embedding", "BCNF"],
        ["resume", "resume_id", "resume_id → candidate_id, file_path, parsed_text, embedding, total_experience, uploaded_at", "BCNF"],
        ["skill", "skill_id", "skill_id → skill_name, category, aliases; skill_name → skill_id", "BCNF"],
        ["job_skill", "(job_id, skill_id)", "(job_id, skill_id) → weight", "BCNF"],
        ["resume_skill", "(resume_id, skill_id)", "(resume_id, skill_id) → proficiency", "BCNF"],
        ["application", "application_id", "application_id → all; (job_id, candidate_id) → application_id; resume_id → candidate_id (see below)", "3NF (controlled redundancy)"],
        ["recommendation", "recommendation_id", "recommendation_id → all; (candidate_id, job_id) → recommendation_id", "BCNF"],
        ["audit_log", "log_id", "log_id → all", "BCNF"],
        ["system_config", "config_key", "config_key → config_value, updated_by, updated_at", "BCNF"],
    ], [3.0, 3.0, 7.2, 2.8], "fds", "Functional dependencies and normal form of each table", size=9)
    d.h4("Deliberate denormalisation (explained as required by IGNOU)")
    d.bl([
        "**Stored embeddings and scores** (`job.embedding`, `resume.embedding`, `application.match_score`, `semantic_score`, `skill_score`, `recommendation.score`) are derived values. They are stored on purpose, for performance (embedding a document costs far more than reading it) and for auditability (the score the recruiter saw is retained). They are recomputable from the base data and are refreshed when the inputs change (FR-5.4).",
        "**`application.candidate_id` and `application.resume_id`.** Because resume_id → candidate_id, candidate_id is formally derivable. It is retained because the application must still identify its applicant after the resume has been deleted (resume_id becomes NULL), and because the key (job_id, candidate_id) enforces “one application per candidate per job”. The redundancy is made safe by the composite foreign key (resume_id, candidate_id) → resume(resume_id, candidate_id), which prevents the two columns from disagreeing.",
        "**`resume.total_experience`** (parsed) and **`candidate_profile.total_experience`** (declared) are two different facts from different sources, not duplicates.",
    ])
    d.h3("Indexing strategy")
    d.tbl(["Index", "Purpose", "Query served"], [
        ["B-tree on `app_user(email)` (unique)", "Login lookup", "Authentication"],
        ["Unique `skill(lower(skill_name))`", "Skill names unique ignoring case", "UC-18, skill-master load"],
        ["`job(status)`, `job(recruiter_id)`", "Open-job filter; recruiter’s jobs", "Browse, recommendations, “my jobs”"],
        ["`application(job_id, match_score DESC)`", "Ranked shortlist without a sort", "UC-13, FR-6.1"],
        ["`application(candidate_id)`", "Candidate’s applications", "UC-10"],
        ["`recommendation(candidate_id, score DESC)`", "Candidate’s recommendation list", "UC-08"],
        ["`job_skill(skill_id)`, `resume_skill(skill_id)`", "Reverse lookup for skill-gap analysis", "FR-11.3"],
        ["`audit_log(created_at)`, `audit_log(user_id)`", "Filtering of the audit log", "UC-21"],
        ["HNSW `job(embedding) vector_cosine_ops` WHERE status = 'open'", "Approximate nearest-neighbour pre-filter of open jobs {cite:hnsw, pgvector}", "Recommendation pre-filter (Sec. 3.5.10)"],
    ], [6.2, 5.2, 4.6], "indexes", "Indexing strategy", size=9.3)
    d.p("The HNSW index is optional at small scale: for a few thousand jobs an exact scan with the `<=>` cosine-distance operator is fast enough, and pgvector then returns exact results. The index is created only if the system tests show that the exact scan misses the proposed target NFR-3.")
    d.h3("Storage estimate")
    d.p("IGNOU requires an estimate of storage requirements {cite:ignou}. {tab:storage} gives an estimate for 10,000 resumes, 2,000 jobs and 50,000 applications. The row sizes are **assumptions** (average resume text 8 KB, original file 200 KB, job description 3 KB); a pgvector `vector(n)` value occupies 4n + 8 bytes {cite:pgvector}, i.e. 1,544 bytes for n = 384. The estimate will be replaced by measured sizes after implementation.")
    d.tbl(["Item", "Calculation", "Size"], [
        ["Resume text", "10,000 × 8 KB", "≈ 78 MB (before compression)"],
        ["Resume vectors", "10,000 × 1,544 B", "≈ 15 MB"],
        ["Job text and vectors", "2,000 × (3 KB + 1,544 B)", "≈ 9 MB"],
        ["Applications", "50,000 × ≈ 100 B", "≈ 5 MB"],
        ["Skill links, users, audit log (estimate)", "lump sum", "≈ 30 MB"],
        ["HNSW index on open jobs", "a small multiple of the vector data", "tens of MB"],
        ["**Database total**", "", "**≈ 0.2 GB**"],
        ["Resume files", "10,000 × 200 KB", "≈ 1.9 GB"],
    ], [5.0, 6.0, 5.0], "storage", "Storage estimate (assumption-based)", size=9.5, bold_rows=(6,))
    d.p("The total is far below the 256 GB of the minimum hardware specification.")
