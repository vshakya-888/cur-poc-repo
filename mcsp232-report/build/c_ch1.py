TITLE = "Intelligent Resume Screening and Job Recommendation System"

OBJ = [
    "To allow candidates to register, build a profile and upload resumes in common formats (PDF/DOCX), and to allow recruiters to register and post jobs.",
    "To automatically parse uploaded resumes using NLP and extract structured fields such as skills, qualifications, total experience and contact details.",
    "To represent resumes and job descriptions as feature vectors using TF-IDF and modern sentence-embedding techniques.",
    "To compute an objective candidate–job match score using similarity-based Machine Learning, and to generate a ranked shortlist of candidates for each job.",
    "To provide each candidate with personalised job recommendations using content-based filtering of their profile and resume.",
    "To provide an application-tracking workflow so that candidates and recruiters can follow the status of each application.",
    "To implement secure, role-based access control for candidates, recruiters and administrators.",
    "To generate analytical reports and dashboards (for example, top-ranked candidates per job, skill-gap summaries and application statistics).",
    "To follow sound software-engineering practice across the full SDLC and to produce complete project documentation.",
]


def run(d):
    d.chapter("Introduction and Objectives")

    d.h2("Background and Motivation")
    d.p("Recruitment is one of the most data-intensive activities of an organisation. A single vacancy can attract hundreds of resumes in different layouts, file formats and writing styles. A recruiter must read, compare and shortlist them within a limited time, which makes manual screening slow, inconsistent and vulnerable to fatigue and unconscious bias. The risk of delegating screening to opaque automated tools is equally real: a widely reported experimental recruiting tool was withdrawn after it was found to disadvantage women {cite:dastin}, and a systematic study of vendors of algorithmic hiring assessments found that the way such tools are built, validated and checked for bias is often poorly documented {cite:raghavan}. A screening system should therefore be accurate enough to be useful, simple enough to be explained, and designed so that a human recruiter always takes the final decision.")
    d.p("On the other side of the market, job seekers find openings through portals that depend largely on keyword search and fixed filters. A candidate who writes “neural networks” may never see a vacancy that asks for “deep learning”, and a search for “ML” may miss a resume that says “machine learning”. Information-retrieval research has long shown that representing documents as weighted term vectors {cite:salton75, salton88} and, more recently, as dense sentence embeddings {cite:sbert} gives a better notion of relevance than literal word overlap. Applying these techniques to resumes and job descriptions is the central idea of this project.")
    d.p("**" + TITLE + "** is a role-based web application that (i) parses uploaded resumes with Natural Language Processing (NLP) into structured information, (ii) converts resumes and job descriptions into numerical vectors, (iii) computes a transparent composite match score for every candidate–job pair, (iv) presents recruiters with a ranked shortlist for each job, and (v) recommends the most relevant open jobs to each candidate. The project is a software-development project that covers the complete Software Development Life Cycle (requirements, analysis, design, coding, testing and documentation), as required by the MCSP-232 guidelines {cite:ignou}.")

    d.h2("Problem Definition")
    d.p("The problem addressed by this project is stated in the approved synopsis and is restated here as a set of observable shortcomings of the current practice:")
    d.tbl(["No.", "Shortcoming of manual screening and keyword portals", "Consequence", "Addressed by"], [
        ["P1", "Manual reading of large volumes of resumes is slow, inconsistent and subject to fatigue and bias.", "Long hiring cycles; qualified candidates overlooked.", "Module 2, 4 (automated parsing and scoring)"],
        ["P2", "Keyword search cannot capture the meaning of skills; differently worded resumes are missed.", "Low recall of relevant candidates and jobs.", "Module 2, 4, 5 (embeddings, alias-aware skill matching)"],
        ["P3", "Job seekers see jobs chosen by simple filters, not by a model of their whole profile.", "Poor job discovery.", "Module 5 (content-based recommendation)"],
        ["P4", "There is no objective, repeatable score for comparing candidates with a job.", "Shortlisting is hard to justify or audit.", "Module 4 (composite, explainable match score)"],
        ["P5", "Status of applications is not visible to both parties in a single workflow.", "Candidates are uninformed; recruiters lose track.", "Module 6 (application tracking)"],
        ["P6", "Managers have no consolidated view of applicants and skill gaps.", "Weak planning and sourcing decisions.", "Module 7 (reports and dashboard)"],
    ], [1.1, 6.4, 4.2, 4.3], "problems", "Problem statements derived from the approved synopsis (Section 5.1)", size=9.5)

    d.h2("Objectives of the Project")
    d.p("The principal objective is to design and develop a reliable, intelligent and user-friendly system that automates resume screening and job recommendation. The nine specific objectives below are quoted from Section 2.2 of the approved synopsis; they are numbered O1–O9 and are used as the reference for traceability throughout this report.")
    d.tbl(["ID", "Objective (as approved)", "Realised by", "Report location"], [
        ["O1", OBJ[0], "Modules 1, 2, 3", "Sec. 3.6.1–3.6.3"],
        ["O2", OBJ[1], "Module 2", "Sec. 3.5.1, 3.6.2"],
        ["O3", OBJ[2], "Modules 2, 3, 4", "Sec. 3.5.3–3.5.5"],
        ["O4", OBJ[3], "Module 4", "Sec. 3.5.6–3.5.9"],
        ["O5", OBJ[4], "Module 5", "Sec. 3.5.10, 3.6.5"],
        ["O6", OBJ[5], "Module 6", "Sec. 3.6.6, 2.7.7"],
        ["O7", OBJ[6], "Modules 1, 8", "Chapter 6"],
        ["O8", OBJ[7], "Module 7", "Chapter 7, Sec. 3.6.7"],
        ["O9", OBJ[8], "All", "Chapters 2, 4, 5; Appendix A"],
    ], [1.0, 8.2, 3.0, 3.8], "objectives", "Approved objectives and their realisation", size=9.5)
    d.h3("Acceptance criteria")
    d.p("The system is designed to satisfy the following acceptance criteria. The tests that verify each of them are specified in Chapter 5.")
    d.bl([
        "A candidate can register, upload a PDF or DOCX resume and review the extracted skills, qualification and experience within one interactive session.",
        "For every job, a recruiter can obtain a ranked list of applicants with a numeric score and the matched and missing skills that explain it.",
        "For every candidate with a resume, the system lists open jobs in descending order of match score, excluding jobs already applied for.",
        "Scores are deterministic: the same resume, job, model version and weights always yield the same score (synopsis NFR “Reliability”).",
        "Each role can reach only the screens and records that its role permits; every status change and administrative action is recorded in an audit log.",
    ])

    d.h2("Project Category")
    d.p("As stated in the synopsis, the project is a web-based application with a Machine Learning/NLP intelligence core and an RDBMS back-end. The three categories, and the part of the system that falls under each, are:")
    d.tbl(["Category (IGNOU Section V list)", "Where it appears in the project"], [
        ["Artificial Intelligence / Machine Learning / NLP", "Resume parsing, skill extraction, TF-IDF and sentence-embedding vectorisation, cosine-similarity matching, content-based recommendation (Modules 2, 4, 5)."],
        ["RDBMS-based web application", "Normalised (3NF) PostgreSQL schema with constraints, views and role-based database privileges; Django ORM (Modules 1, 3, 6, 7, 8)."],
        ["Object-Oriented software development", "Object-oriented analysis and design with UML (use-case, class, sequence, activity, state diagrams); Python and Django."],
    ], [5.5, 10.5], "category", "Project categories", size=10)

    d.h2("Scope of the Solution")
    d.h3("In scope")
    d.bl([
        "Role-based web application for candidates, recruiters and administrators.",
        "Automated parsing of text-based PDF and DOCX resumes and structured information extraction.",
        "Semantic vectorisation of resumes and job descriptions and computation of an explainable composite match score.",
        "Ranked candidate shortlisting for recruiters and personalised job recommendations for candidates.",
        "Application tracking, dashboards and analytical reports (PDF/CSV export).",
    ])
    d.h3("Out of scope")
    d.bl([
        "Automated interview scheduling, video interviewing and offer-letter generation.",
        "Online payments and paid job-promotion features.",
        "Native mobile applications (the web interface is responsive but is not a separate app).",
    ])
    d.h3("Assumptions and constraints")
    d.bl([
        "Resumes and job descriptions are written mainly in English.",
        "Resumes are text-based documents. The libraries named in the synopsis extract embedded text, not pixels, so a scanned image-only PDF cannot be parsed and is rejected with a message (Sec. 3.5.1); optical character recognition is not provided.",
        "The pre-trained sentence-embedding model is used as released; no model training or fine-tuning is part of the scope.",
        "The system supports a recruiter’s decision; it does not take hiring decisions. The final decision always rests with a human.",
        "The development, test and demonstration environment is a single machine meeting the minimum hardware specification of the synopsis (Intel Core i5 8th gen or equivalent, 8 GB RAM – 16 GB recommended – and a 256 GB SSD).",
        "Test data will be synthetic or consented; no real candidate data will be used without consent (see Sec. 2.3.5 and Chapter 6).",
    ])

    d.h2("Users and Roles")
    d.tbl(["Role", "Typical user", "Main goals", "Principal modules"], [
        ["Candidate", "Job seeker", "Create profile, upload resume, review parsed data, discover matching jobs, apply, track status.", "1, 2, 5, 6"],
        ["Recruiter", "HR professional or hiring manager of an organisation", "Post jobs with weighted required skills, view ranked applicants, update status, obtain reports.", "1, 3, 4, 6, 7"],
        ["Administrator", "System owner / operator", "Maintain skill master and users, configure scoring weights, review audit logs.", "1, 8"],
    ], [2.4, 3.8, 7.0, 2.8], "roles", "User roles of the system", size=9.5)

    d.h2("Technology Platform")
    d.p("The technologies below are those approved in Section 4 of the synopsis. The “Reason for selection” column records the design rationale; the versions are the ones named in the synopsis. The IGNOU guidelines ask for the latest versions of software packages {cite:ignou}. At the time of writing, Django 5.2 is a long-term-support release whose security support runs until April 2028, while Django 6.x releases are also available {cite:djangodl}; the synopsis specifies “Django 5.x”, and this report therefore designs for Django 5.2 LTS. Whether to move to a 6.x release is a decision to be confirmed with the guide (Appendix A, item R-13).")
    d.tbl(["Layer", "Technology (synopsis)", "Reason for selection"], [
        ["Language", "Python 3.12 {cite:python}", "Mature NLP/ML ecosystem; one language for web, parsing and ML code."],
        ["Web / API", "Django 5.x, Django REST Framework {cite:django, drf}", "Batteries-included MVT framework: ORM, authentication, CSRF and XSS protection, admin; DRF for the REST layer."],
        ["Front end", "HTML5, CSS3, Bootstrap 5, JavaScript {cite:bootstrap}", "Responsive, server-rendered pages with light client scripts; React is optional in the synopsis and is not used in this design."],
        ["Database", "PostgreSQL 16 with pgvector {cite:postgres, pgvector}", "Relational integrity plus vector columns and cosine-distance search in one engine."],
        ["NLP", "spaCy, NLTK {cite:spacy, nltk}", "Tokenisation, lemmatisation, named-entity recognition, rule-based phrase matching."],
        ["ML", "scikit-learn, sentence-transformers, NumPy, pandas {cite:sklearn, sbert, numpy, pandas}", "TF-IDF, cosine similarity, pre-trained sentence embeddings, numeric computation."],
        ["Document parsing", "pdfplumber / PyMuPDF, python-docx {cite:pdfplumber, pymupdf, pydocx}", "Text extraction from PDF and DOCX."],
        ["Deployment", "Gunicorn, Nginx {cite:gunicorn, nginx}", "WSGI application server behind a TLS-terminating reverse proxy."],
        ["Tooling", "Git and GitHub; VS Code or PyCharm", "Version control and development environment."],
    ], [2.4, 6.2, 7.4], "stack", "Technology stack and rationale", size=9.5)
    d.p("**Hardware (minimum, from the synopsis):** Intel Core i5 (8th gen) or equivalent, quad-core; 8 GB RAM (16 GB recommended for model loading); 256 GB SSD; display 1366 × 768 or higher; Internet access for package installation and deployment. **Development operating system:** Windows 11 or Ubuntu 24.04 LTS.")

    d.h2("Organisation of the Report")
    d.p("The report follows the order of topics prescribed in Section VI of the IGNOU guidelines {cite:ignou}. {tab:ignoumap} maps every required component to the chapter that satisfies it and states honestly whether the component can currently be satisfied in full.")
    d.tbl(["IGNOU required component (Section VI.2)", "Where in this report"], [
        ["Table of contents with page numbering", "Front matter"],
        ["Introduction / objectives", "Chapter 1"],
        ["System analysis: identification of need", "Sec. 2.1"],
        ["Project planning and scheduling (PERT and Gantt charts); cost and effort estimation", "Sec. 2.5"],
        ["Software requirement specifications (SRS)", "Sec. 2.6"],
        ["Software-engineering paradigm applied", "Sec. 2.4"],
        ["Data models: DFD, state / sequence diagrams, ER model, class, use-case and activity diagrams; data dictionary", "Sec. 2.7, 2.8"],
        ["System design: modularisation, data integrity and constraints, database design, procedural and object-oriented design", "Chapter 3"],
        ["User-interface design", "Sec. 3.8"],
        ["Test cases (unit and system)", "Sec. 5.4–5.6"],
        ["Coding: SQL for creation, data insertion and access rights; code with comments and descriptions", "Chapter 4"],
        ["Standardisation of coding, error handling, parameter passing, validation checks", "Sec. 4.4"],
        ["Testing: techniques, strategies, plan, debugging and code improvement", "Chapter 5"],
        ["System security measures: database/data security, user profiles and access rights", "Chapter 6"],
        ["Reports (sample layouts) and screen layouts", "Chapter 7, Sec. 3.8"],
        ["Future scope and further enhancement", "Chapter 8"],
        ["Bibliography, appendices, glossary", "Back matter"],
        ["Approved proforma and proposal; guide bio-data; certificate of originality", "Part A; front matter"],
    ], [10.5, 5.5], "ignoumap", "Mapping of IGNOU report components to this report", size=9.3)

    d.h2("Project Status and Basis of the Content")
    d.p("The report separates four kinds of statement so that the reader can tell what each rests on. **Proposed design** is what the system is designed to be; it is specified in this report but is not claimed to exist. **Documented functionality** is the behaviour the system must have, as set out in the requirements and module specifications. **Actual implementation** is the software artefacts that have been written: the database scripts and the reference source code of Chapter 4. **Actual verification** is what has genuinely been run and observed. {tab:evidence} records the position for each aspect of the project.")
    d.tbl(["Aspect", "Proposed design / documented functionality", "Actual implementation", "Actual verification"], [
        ["Requirements and analysis models (Ch. 2)", "Specified from the approved synopsis: SRS, DFD, UML and ER models, data dictionary.", "–", "Checked for consistency against the synopsis and the IGNOU guidelines."],
        ["Architecture and deployment (Sec. 3.2, Ch. 6)", "Three-tier design with Nginx, Gunicorn, Django and PostgreSQL.", "Nginx and Django security-settings excerpts written.", "The Nginx excerpt passes the `nginx -t` syntax test; the settings excerpt is syntax-checked. The system has not been deployed."],
        ["Database (Sec. 3.4, 4.2)", "13 tables with keys, constraints, views and roles.", "SQL scripts for schema, seed data, views and roles.", "Executed on PostgreSQL 16 with pgvector: all objects were created without error and the integrity rules were probed on sample rows."],
        ["Core algorithms (Sec. 3.5)", "Parsing pipeline, TF-IDF and embedding vectorisation, weighted skill overlap, match score, ranking, recommendation.", "Reference source for scoring, experience computation, resume validation and extraction, access control, application service and vector pre-filter (Sec. 4.3).", "Syntax-checked with Python 3.12; the scoring and experience modules and the DOCX text extraction and file-validation functions were run on small sample inputs. No unit-test suite has been run; the framework-dependent modules were not executed."],
        ["Application modules 1–8 (Sec. 3.6)", "Module specifications with process logic and validation.", "Beyond the components above, the application code is not part of this report.", "No application-level results are reported."],
        ["User interface (Sec. 3.8, Ch. 7)", "Wireframes and report layouts.", "–", "No screenshots are included."],
        ["Test cases (Ch. 5)", "119 test cases with expected results, derived from the requirements.", "Specifications only.", "No test execution results are reported."],
        ["Match-quality evaluation (Sec. 5.7)", "Evaluation protocol.", "–", "Not performed; no accuracy figures are reported."],
    ], [3.3, 4.9, 3.9, 3.9], "evidence", "Basis of each part of the report", size=8.6)

    d.h2("Reading Conventions")
    d.p("Chapter and section numbers are used for cross-references (for example, “Sec. 3.5.7”). Figures and tables are numbered by chapter. Requirement identifiers are FR-n (functional, from the synopsis, with sub-requirements FR-n.m) and NFR-n; use cases are UC-nn; data flows are Fnn; processes are n.0; data stores are Dn; test cases are TC-xxx-nn. A trailing asterisk on a database column or table (for example `is_active *`) marks a refinement that is not in the approved synopsis; all such refinements are listed and justified in Appendix A.")
