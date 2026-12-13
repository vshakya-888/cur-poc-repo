import os

SN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snippets")


def src(name):
    return open(os.path.join(SN, name)).read()


def run(d):
    d.chapter("Coding")
    d.status("Standards and reference design complete", "Application code not written", "Not tested")
    d.callout("pend", "IMPLEMENTATION STATUS – PENDING.", "The application has **not** been developed. This chapter therefore does not contain “the complete project coding” required by IGNOU. It contains (i) the implementation plan, (ii) SQL scripts for database creation, data loading and access rights, (iii) **design-stage reference code** for the core components, (iv) the coding standards that will be applied, and (v) an implementation status register. Reference code is *not* part of a delivered system; it shows the intended structure and is subject to change during development.".replace("*not*", "**not**"))
    d.p("**What has and has not been checked.** The SQL scripts in Sec. 4.2 were executed while this report draft was being prepared, on an empty PostgreSQL 16 database with the pgvector extension; the tables, constraints, indexes, views and roles were created without error, and a few probe rows confirmed the key integrity rules (the ownership foreign key of an application, the one-application-per-job rule, the status and e-mail checks, and survival of an application when its resume is deleted). The Python reference code was syntax-checked with Python 3.12, and the two framework-independent modules (`scoring.py`, `experience.py`) were run once on illustrative inputs to catch slips. The Django- and DRF-dependent files and the Nginx and Django settings excerpts of Chapter 6 were not run in an application (the Nginx excerpt passed `nginx -t`). This verifies the scripts, **not** an application. No test cases or test results are claimed (Chapter 5).")
    d.callout("ph", "STUDENT ACTION.", "These checks were performed in the drafting environment, not on the student’s own machine. Before submission, re-run `schema.sql`, `seed.sql`, `views.sql` and `roles.sql` on your PostgreSQL 16 + pgvector installation and confirm the statement above (or correct it).")
    d.h2("Implementation Plan and Development Environment")
    d.p("Implementation follows the four increments of Sec. 2.4 and the PERT activities C–G. The planned environment set-up is below. The commands are the intended procedure and are **to be verified on the student’s machine**; exact package versions are to be pinned in `requirements.txt` after the first successful installation, in line with the IGNOU instruction to use the latest versions of the packages {cite:ignou}.")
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

    d.h2("Reference Code for the Core Components")
    d.p("Each listing follows the commenting rule of the IGNOU guidelines: a docstring states the purpose, input, output and raised errors; parameter and variable names describe their meaning; and the logic is explained where it is not obvious.")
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

    d.h2("Implementation Status Register")
    d.tbl(["Module / component", "Reference design", "Code written", "Unit tests written", "Integrated", "Evidence needed from the student"], [
        ["1  Authentication and RBAC", "Done", "No", "No", "No", "Source, migrations, screenshots S02, S03"],
        ["2  Resume upload and parsing", "Done", "No", "No", "No", "Source, parsed examples, screenshots S06"],
        ["3  Job posting", "Done", "No", "No", "No", "Source, screenshots S07, S08, S13, S14"],
        ["4  Matching and screening", "Done", "No", "No", "No", "Source, evaluation results (Sec. 5.7), screenshot S15"],
        ["5  Recommendation", "Done", "No", "No", "No", "Source, screenshot S09"],
        ["6  Application tracking", "Done", "No", "No", "No", "Source, screenshots S10, S11"],
        ["7  Reports and dashboard", "Done", "No", "No", "No", "Source, sample outputs, screenshots S12, S17"],
        ["8  Administration", "Done", "No", "No", "No", "Source, screenshots S18–S21"],
        ["Deployment (Nginx, Gunicorn, TLS)", "Done", "No", "–", "No", "Configuration files, deployment notes"],
        ["Database scripts", "Done; scripts executed once on an empty PostgreSQL 16 database", "Scripts only", "–", "No", "Final migrations"],
        ["Executable CD for the last page", "–", "Impossible until the application exists", "–", "–", "Copy of the working project on CD"],
    ], [3.8, 2.9, 2.0, 1.9, 1.5, 3.9], "status_reg", "Implementation status register", size=8.5)
    d.callout("ph", "COMPLETE PROJECT CODING – PENDING.", "When the application exists, the full source code (with the commenting described above) is to be added as an appendix or as an additional section, and a copy of the executable project is to be attached on CD to the last page, as IGNOU requires. IGNOU states that the page limit of 100–125 pages excludes coding.")
