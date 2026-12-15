import os

SN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snippets")


def src(name):
    return open(os.path.join(SN, name)).read()


def run(d):
    d.chapter("Coding")
    d.p("This chapter documents the coding side of the project: the implementation approach and environment (Sec. 4.1); the SQL for database creation, data loading and access rights (Sec. 4.2); the source code of the core components (Sec. 4.3); and the coding standards, error handling and validation conventions applied to all code (Sec. 4.4). The extent of what has been implemented and verified is stated in Sec. 1.9 and summarised below.")
    d.p("**Extent of implementation and verification.** {tab:listings} states, for every listing in this chapter, what has actually been run and what is presented only as reference source. “Executed” means that the file was run in the environment used to prepare this report and the outcome was observed; it does not mean that a test suite was run. No listing has been integrated into a running Django application, and the complete application is not part of this report.")
    d.tbl(["Listing", "Depends on", "What was actually done", "Not done"], [
        ["`schema.sql`", "PostgreSQL 16, pgvector", "Executed on PostgreSQL 16.16 with pgvector: all tables, constraints and indexes were created without error. Probe rows confirmed the ownership foreign key of an application, the one-application-per-job rule, the status and e-mail checks, survival of an application when its resume is deleted, and the case-insensitive uniqueness of skill names.", "Performance of the indexes; HNSW recall."],
        ["`seed.sql`", "psql", "Executed with a three-row sample CSV; the duplicate that differed only in case was skipped.", "The real skill master has not been compiled."],
        ["`views.sql`", "PostgreSQL 16", "Executed: the three views were created; the shortlist view was queried on one probe row.", "Report output on realistic data."],
        ["`roles.sql`", "PostgreSQL 16", "Executed: roles created and privileges granted.", "The effect of the privileges (for example, refusal of UPDATE on `audit_log`) was not tested."],
        ["`scoring.py`", "NumPy", "Executed on small sample inputs; the worked example of Sec. 3.5.8 was reproduced.", "No unit-test suite."],
        ["`experience.py`", "Python standard library", "Executed on sample date ranges, including overlapping ranges, “Present”, year-only dates and a word such as “Marketing” before a year.", "No unit-test suite; real resumes."],
        ["`parser.py`", "pdfplumber, PyMuPDF, python-docx", "File validation and DOCX text extraction (in document order) were executed on a small generated DOCX file and on a file with a false PDF signature.", "PDF text extraction, `clean_text` and `extract_text` were not executed."],
        ["`services.py`, `permissions.py`, `models_excerpt.py`, `recommend.py`", "Django, DRF, pgvector (and, for `services.py`, the matching engine, which is not listed)", "Syntax-checked with Python 3.12 only. These are reference source showing the intended integration; they are framework-dependent and incomplete without the rest of the application.", "Not executed."],
        ["`settings_security.py`", "Django 5.2", "Syntax-checked only.", "Not run in a Django project."],
        ["`nginx.conf` (Chapter 6)", "Nginx", "Passed the server’s configuration syntax test (`nginx -t`).", "Not deployed."],
    ], [3.3, 3.0, 6.2, 3.5], "listings", "Verification actually performed on each listing", size=8.4)

    d.h2("Implementation Approach and Development Environment")
    d.p("Implementation follows the four increments of Sec. 2.4 and the PERT activities C–G. The development environment is set up as shown below. The commands describe the intended procedure; exact package versions are pinned in `requirements.txt` after the first installation, in line with the IGNOU instruction to use the latest versions of the packages {cite:ignou}.")
    d.code("""
# 1. Python environment (Python 3.12)
python3.12 -m venv .venv && source .venv/bin/activate          # Windows: .venv\\Scripts\\activate
pip install "Django>=5.2,<6" djangorestframework "psycopg[binary]" pgvector \\
            spacy nltk scikit-learn sentence-transformers numpy pandas \\
            pdfplumber PyMuPDF python-docx gunicorn reportlab
python -m spacy download en_core_web_sm
python -c "import nltk; nltk.download('stopwords'); nltk.download('wordnet')"

# 2. PostgreSQL 16 with pgvector (Ubuntu 24.04 package names assumed)
sudo apt install postgresql-16 postgresql-16-pgvector
sudo -u postgres createdb irsjr && sudo -u postgres psql -d irsjr -c "CREATE EXTENSION vector;"

# 3. Project
django-admin startproject irsjr . && python manage.py startapp accounts   # ... one per module
python manage.py makemigrations && python manage.py migrate
""")

    d.h2("SQL for Database Creation, Data Loading and Access Rights")
    d.p("IGNOU asks for SQL commands/object descriptions for (i) data or database creation with constraints, (ii) data collection, cleaning and insertion, and (iii) access rights for different users {cite:ignou}. In the implementation the Django migrations will create the tables; the SQL below is the authoritative physical schema, used to review the migrations and to deploy without Django if required. Composite foreign keys are not supported by Django models, so the ownership constraint of APPLICATION is added through a raw-SQL migration.")
    d.h3("Database and constraint creation")
    d.code(src("schema.sql"), size=7.6)
    d.h3("Data collection, cleaning and insertion")
    d.p("The **skill master** is the only reference data the system needs before use. It will be compiled from a curated CSV (columns `skill_name`, `category`, `aliases` separated by “|”). Candidate sources are the public skill taxonomies ESCO and O*NET {cite:esco, onet} and the skill lists of public job postings; the licence terms of any source must be checked before reuse. The load below trims whitespace, removes empty names, de-duplicates case-insensitively and splits the alias column; rows that already exist are skipped.")
    d.code(src("seed.sql"))
    d.p("**Test data.** Resumes and jobs for testing will be generated or collected as described in Appendix D: synthetic resumes created from templates with controlled skills and experience, and job descriptions written by the student. Because the true match is known by construction for synthetic data, they support unit tests of the parser and score; human-labelled samples are needed for ranking quality (Sec. 5.7). Resumes of real persons will be used only with written consent. Cleaning steps for any collected text are those of the parsing pipeline (Sec. 3.5.1). Insertion of generated records will use the application services (so that parsing, embedding and constraints are exercised) or `COPY` for bulk reference data.")
    d.h3("Access rights (users, roles, privileges)")
    d.code(src("roles.sql"))
    d.p("Two database roles are used: the application role with data-manipulation rights on the application tables and INSERT-only rights on the audit log, and a reporting role limited to the read-only views below. Django’s own tables (sessions, authentication) require the application role to have equivalent rights and are omitted for brevity. Migrations are run by a separate owner role.")
    d.code(src("views.sql"))

    d.h2("Source Code of the Core Components")
    d.p("The listings are the source of the core components. Each follows the commenting rule of the IGNOU guidelines: a docstring states the purpose, input, output and raised errors; parameter and variable names describe their meaning; and the logic is explained where it is not obvious. The Django-dependent listings show the intended integration with the framework.")
    d.h3("Scoring functions (Module 4)")
    d.code(src("scoring.py"), size=7.6)
    d.h3("Experience computation (Module 2)")
    d.code(src("experience.py"), size=7.6)
    d.h3("Resume validation and text extraction (Module 2)")
    d.code(src("parser.py"), size=7.6)
    d.h3("Job model with constraints and vector index (Module 3)")
    d.code(src("models_excerpt.py"), size=7.6)
    d.h3("Role-based access control (Module 1)")
    d.code(src("permissions.py"), size=7.6)
    d.h3("Applying to a job (Module 6)")
    d.code(src("services.py"), size=7.6)
    d.h3("Vector pre-filter for recommendations (Module 5)")
    d.code(src("recommend.py"), size=7.6)

    d.h2("Standardisation of Coding")
    d.tbl(["Aspect", "Standard adopted"], [
        ["Style", "PEP 8 {cite:pep8} enforced by an automatic formatter and linter before each commit; maximum line length 99 characters."],
        ["Naming", "`snake_case` for functions, variables and modules; `CapWords` for classes; `UPPER_CASE` for constants (for example `MIN_CHARS`, `MAX_YEARS`); database objects lower-case with underscores; no magic numbers – thresholds are named constants or configuration."],
        ["Structure", "One responsibility per function; functions ≤ 40 lines where practical; nesting depth ≤ 3 (guard clauses instead of deep `if` chains); business rules in services, not in views or templates."],
        ["Types", "Type hints on all public functions; data classes for values passed between layers (`ParsedResume`, `ScoreResult`)."],
        ["Documentation", "PEP 257 docstrings {cite:pep257} stating purpose, inputs, outputs and exceptions; comments explain intent and non-obvious decisions, never narrate the code."],
        ["Version control", "Git with small, descriptive commits; feature branches per increment; tags at the end of each increment."],
        ["Dependencies", "Pinned in `requirements.txt`; no unused packages."],
    ], [3.0, 13.0], "standards", "Coding standards", size=9.5)
    d.h3("Code efficiency")
    d.bl([
        "Models (spaCy, sentence-transformer) are loaded once per worker and reused; the skill `PhraseMatcher` is cached and rebuilt only when the skill master changes.",
        "Embeddings are computed once, at upload or at job save; scoring reads stored vectors; recommendation uses the vector index.",
        "Queries use `select_related` / `prefetch_related` and bulk inserts (`bulk_create`) to avoid N+1 query patterns; list screens are paginated.",
        "Vector arithmetic uses NumPy rather than Python loops.",
        "Performance claims are made only after measurement (Sec. 5.6).",
    ])
    d.h3("Error handling")
    d.tbl(["Situation", "Handling"], [
        ["Invalid user input", "Validation errors are raised as `ValidationError` / DRF `ValidationError` and shown next to the field (HTTP 400)."],
        ["Business-rule violation", "Domain exceptions such as `ApplicationError(code)`, mapped to HTTP 400, 403 or 409 by the view."],
        ["Resume cannot be parsed", "`ResumeError` / `NoTextError`: user-facing message; the stored file is deleted; nothing persisted."],
        ["Authorisation failure", "HTTP 403 (or redirect to login); the attempt is logged."],
        ["Unexpected error", "Caught by Django’s error handler; the user sees a neutral error page; the stack trace goes to the server log only; `DEBUG = False`."],
        ["Database error", "Wrapped in `transaction.atomic`; rolled back as a unit; compensating action for files (delete)."],
        ["Missing model or index", "Clear start-up check; fall back to exact vector scan if the index is absent."],
    ], [4.5, 11.5], "errors", "Error-handling strategy", size=9.5)
    d.h3("Parameter passing and calling conventions")
    d.p("Functions take explicit parameters rather than reading global state; configuration values (weights, limits, model name) are read once by the caller and passed down, which keeps scoring functions pure and testable. Keyword arguments are used when a call has more than three parameters. Mutable arguments are not modified in place (`scoring.py` returns new tuples and a frozen data class). Large objects (vectors, texts) are passed by reference; copies are made only where a function must change data. Service functions receive their collaborators (for example the matching engine) as arguments, which allows test doubles to be injected.")
    d.h3("Validation checks in code")
    d.p("Validation is layered: field validators in forms and serialisers; model constraints (`CheckConstraint`, `UniqueConstraint`); database constraints (Sec. 3.4.4); and assertions of invariants inside algorithms (for example, `0 ≤ w_{1} ≤ 1` in `match_score`). Each rule of {tab:inputs} maps to at least one of these layers and to a test case in Chapter 5.")
    d.h3("Comment template")
    d.p("For each function the following documentation is required (IGNOU assessment guideline on comments and description of code {cite:ignou}): purpose; input parameters with data types; output; exceptions; main variables; other functions called and functions that call it; and a short description of the logic. The listings above show the pattern.")
