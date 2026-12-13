DG = "/agent/repos/cur-poc-repo/mcsp232-report/diagrams/"


def modspec(d, key, title, rows):
    d.tbl(["Aspect", "Specification"], rows, [3.2, 12.8], key, title, size=9, first_col_bold=True, zebra=False)


def run(d):
    d.h2("Detailed Module Specifications")
    d.p("Each module is specified by its purpose, requirements, inputs and outputs, process logic, data structures, tables, validation and error handling. The synopsis asks for the number of modules and their description to give an estimate of the student’s effort; {tab:modfp} therefore shows the unadjusted function points (Sec. 2.5.2) attributable to each module.")
    d.tbl(["Module", "UFP", "Share", "Remark"], [
        ["1  User Management and Authentication", "21", "11 %", "Largely framework-supported (Django authentication)."],
        ["2  Resume Upload and Parsing (NLP)", "40", "21 %", "Highest functional size; the NLP pipeline adds algorithmic effort that function points under-represent."],
        ["3  Job Posting and Management", "24", "13 %", ""],
        ["4  Matching and Screening Engine", "10", "5 %", "Small in function points, large in algorithmic and evaluation effort."],
        ["5  Job Recommendation Engine", "14", "7 %", "Reuses the Module 4 scoring."],
        ["6  Application Tracking", "23", "12 %", ""],
        ["7  Reports and Dashboard", "20", "11 %", "Includes PDF and CSV export."],
        ["8  Administration", "37", "20 %", "Skill master, users, weights, audit log; partly through Django admin."],
        ["**Total**", "**189**", "**100 %**", "Equals the UFP of {tab:fp_count}."],
    ], [6.2, 1.6, 1.8, 6.4], "modfp", "Estimated size of each module (unadjusted function points)", size=9.3, align=["left", "center", "center", "left"])

    d.h3("Module 1 – User Management and Authentication")
    modspec(d, "m1", "Specification of Module 1", [
        ["Purpose", "Register users, authenticate them, create sessions and enforce role-based access control for the three roles."],
        ["Requirements / use cases", "FR-1.1 to FR-1.7; UC-01, UC-02."],
        ["Inputs", "Registration form: full_name, email, password, role (candidate or recruiter), and for recruiters organisation and designation. Login form: email, password."],
        ["Outputs", "Session cookie; redirect to the role’s dashboard; validation or authentication messages; audit entries for login events."],
        ["Process logic", "**Registration:** validate fields → lower-case the e-mail → check uniqueness → validate password policy → create the user (the password is hashed with a per-password salt by Django’s hasher) → create the CandidateProfile or Recruiter (with Organisation) record in one transaction → log in and redirect.\n**Login:** authenticate by e-mail and password → refuse inactive accounts → create the session → write an audit entry → redirect by role.\n**Authorisation:** every view declares the permission classes it needs (`IsCandidate`, `IsRecruiter`, `IsAdministrator`, `IsJobOwner`); the check runs before any data are read."],
        ["Data structures", "User model with `role`; permission classes; session store; throttle counters."],
        ["Tables", "app_user, candidate_profile, recruiter, organization."],
        ["Validation and errors", "Duplicate e-mail → field error; weak password → list of failed rules; wrong credentials → one generic message; inactive account → explicit message; unauthenticated → redirect to login; wrong role → HTTP 403; repeated attempts → HTTP 429."],
        ["Security", "Salted password hashing; CSRF protection on forms and session-authenticated API calls; secure, HttpOnly session cookie; generic error messages to avoid user enumeration."],
        ["Status", "{{ok:Design complete}} {{pend:Not implemented}} {{test:Not tested}}"],
    ])

    d.h3("Module 2 – Resume Upload and Parsing (NLP)")
    modspec(d, "m2", "Specification of Module 2", [
        ["Purpose", "Let candidates maintain a profile and upload resumes; convert each resume into structured data and a vector."],
        ["Requirements / use cases", "FR-2.1 to FR-2.4, FR-3.1 to FR-3.7; UC-03 to UC-06."],
        ["Inputs", "Profile form; resume file (PDF/DOCX); skill edits made by the candidate on the review screen."],
        ["Outputs", "Parsed summary (name, contact, education level, experience, skills); stored RESUME and RESUME_SKILL rows; error messages."],
        ["Process logic", "The nine-step pipeline of Sec. 3.5.1: validate → extract → clean → segment → extract entities → extract skills → compute experience → embed → persist. After persistence the candidate reviews the parsed summary and may remove or add skills before confirming."],
        ["Data structures", "`ParsedResume` data class; spaCy `Doc` and `PhraseMatcher`; set of skill ids; list of intervals; NumPy vector."],
        ["Tables", "candidate_profile, resume, resume_skill, skill (read)."],
        ["Validation and errors", "File type / signature / size; empty or image-only document; model unavailable; database failure → full rollback and file deletion."],
        ["Security", "Generated file names; storage outside the web root; no execution of uploaded content; downloads only through an authorised view."],
        ["Status", "{{ok:Design complete}} {{pend:Not implemented}} {{test:Not tested}}"],
    ])

    d.h3("Module 3 – Job Posting and Management")
    modspec(d, "m3", "Specification of Module 3", [
        ["Purpose", "Let recruiters create, edit and close jobs with weighted required skills; let candidates browse and search open jobs."],
        ["Requirements / use cases", "FR-4.1 to FR-4.6; UC-07, UC-12."],
        ["Inputs", "Job form (title, description, minimum experience, location, employment type); required skills with weights; search filters."],
        ["Outputs", "JOB and JOB_SKILL rows; job embedding; job lists and detail pages."],
        ["Process logic", "Validate → save job and skills in one transaction → build the embedding text (title, description, required skill names) → embed → store. On edit, the embedding is recomputed if title, description or skills changed. Closing sets `status = closed`; closed jobs are removed from recommendations and refuse applications. Search builds a parameterised query from the filters over open jobs."],
        ["Data structures", "Job and JobSkill models; filter object; weight dictionary."],
        ["Tables", "job, job_skill, skill (read), recruiter."],
        ["Validation and errors", "Mandatory fields; weight in (0, 1]; no duplicate skill; at least one skill before publishing; only the owner may edit (403 otherwise)."],
        ["Security", "Object-level permission `IsJobOwner`; escaped output of free text."],
        ["Status", "{{ok:Design complete}} {{pend:Not implemented}} {{test:Not tested}}"],
    ])

    d.h3("Module 4 – Matching and Screening Engine (ML core)")
    modspec(d, "m4", "Specification of Module 4", [
        ["Purpose", "Compute the composite match score of a resume–job pair and produce ranked shortlists."],
        ["Requirements / use cases", "FR-5.1 to FR-5.4, FR-6.1 to FR-6.3; UC-11, UC-13."],
        ["Inputs", "Resume (vector, skills), job (vector, weighted skills), weight w_{1}, backend choice, scoring request (F32)."],
        ["Outputs", "match_score, semantic_score, skill_score, matched and missing skills; ranked list."],
        ["Process logic", "As in Sec. 3.5.6–3.5.9 and {fig:dfd2} and {fig:matching_flow}: pre-process → vectorise → map skills → compute cosine and weighted overlap → combine with w_{1}, w_{2} → clamp and round → persist → rank."],
        ["Data structures", "NumPy vectors; `dict[int, float]` weights; `set[int]` skills; heap; `SimilarityBackend` interface."],
        ["Tables", "application (scores written), job, job_skill, resume, resume_skill, system_config (read)."],
        ["Validation and errors", "Missing embedding → generated on the fly; vector of unexpected length → error; job without skills → WSO defined as 0 and a warning; scores outside [0, 100] impossible by construction (asserted)."],
        ["Security", "Called only from server-side services after the RBAC check; not exposed as a public endpoint for arbitrary pairs."],
        ["Status", "{{ok:Design complete}} {{pend:Not implemented}} {{test:Not tested}}; match quality {{test:not evaluated}}."],
    ])

    d.h3("Module 5 – Job Recommendation Engine (ML)")
    modspec(d, "m5", "Specification of Module 5", [
        ["Purpose", "Give each candidate an ordered list of the most relevant open jobs."],
        ["Requirements / use cases", "FR-7.1 to FR-7.5, FR-11.5; UC-08."],
        ["Inputs", "Candidate id; parameters N (list length), M (pre-filter size), minimum score, w_{1}."],
        ["Outputs", "Ordered list with score, matched and missing skills; RECOMMENDATION rows."],
        ["Process logic", "Sec. 3.5.10 and {fig:recommend_flow}: load resume → candidate set → pre-filter by cosine distance → re-rank with the full score → keep top N → upsert."],
        ["Data structures", "Query set of open jobs; pgvector distance expression; list of scored items; heap."],
        ["Tables", "recommendation, job, job_skill, resume, resume_skill, application (to exclude applied jobs)."],
        ["Validation and errors", "No resume → cold-start branch with notice; no suitable job → explanatory message; index unavailable → exact scan."],
        ["Security", "A candidate can read only his or her own recommendations."],
        ["Status", "{{ok:Design complete}} {{pend:Not implemented}} {{test:Not tested}}"],
    ])

    d.h3("Module 6 – Application Tracking")
    modspec(d, "m6", "Specification of Module 6", [
        ["Purpose", "Let candidates apply and follow their applications; let recruiters move applications through the workflow."],
        ["Requirements / use cases", "FR-8.1, FR-8.2, FR-9.1, FR-9.2; UC-09, UC-10, UC-15."],
        ["Inputs", "Application request (job, resume); status change request."],
        ["Outputs", "APPLICATION row with score and status; status list; audit entries."],
        ["Process logic", "**Apply:** open a transaction → lock the job row (`select_for_update`) → check job is open and no duplicate → check that the resume belongs to the candidate → call the matching engine → insert. **Status change:** check ownership → look up the transition in the state machine table → update and log in one transaction."],
        ["Data structures", "State machine dictionary `ALLOWED = {applied: {shortlisted, rejected}, shortlisted: {interview, rejected}, interview: {rejected}}`."],
        ["Tables", "application, job, resume, audit_log."],
        ["Validation and errors", "Closed job or duplicate → 409/400; foreign resume → 403; illegal transition → 400; not the job’s recruiter → 403."],
        ["Security", "Object-level checks; every status change audited."],
        ["Status", "{{ok:Design complete}} {{pend:Not implemented}} {{test:Not tested}}"],
    ])

    d.h3("Module 7 – Reports and Dashboard")
    modspec(d, "m7", "Specification of Module 7", [
        ["Purpose", "Provide the analytical reports and dashboards of the synopsis."],
        ["Requirements / use cases", "FR-11.1 to FR-11.6; UC-13, UC-16, UC-17."],
        ["Inputs", "Report type and parameters (job, date range, status filter, format)."],
        ["Outputs", "HTML report, CSV file (Python `csv` module), PDF file. PDF generation needs a library that is not named in the synopsis; ReportLab is proposed (Appendix A, item R-10)."],
        ["Process logic", "Read through database **views** (v_job_shortlist, v_application_pipeline, v_skill_gap) with the reporting role; format; export. The skill-gap report counts, for a job, how many applicants lack each required skill."],
        ["Data structures", "Database views; pandas data frames for aggregation (optional); exporter classes."],
        ["Tables / views", "application, job, job_skill, resume_skill, skill (via views)."],
        ["Validation and errors", "Unknown job or no data → empty report with message; unauthorised job → 403."],
        ["Security", "Reports limited to the recruiter’s own jobs; read-only database role."],
        ["Status", "{{ok:Design complete}} {{pend:Not implemented}} {{test:Not tested}}"],
    ])

    d.h3("Module 8 – Administration")
    modspec(d, "m8", "Specification of Module 8", [
        ["Purpose", "Maintain the master data and configuration and give the administrator traceability."],
        ["Requirements / use cases", "FR-10.1 to FR-10.5; UC-18 to UC-21."],
        ["Inputs", "Skill add/edit/delete; user activation and role changes; weight w_{1}; audit-log filters."],
        ["Outputs", "Updated SKILL, USER, SYSTEM_CONFIG rows; audit-log listing."],
        ["Process logic", "Skill and user maintenance through Django admin or a custom console; weight change validates 0 ≤ w_{1} ≤ 1, stores it, writes an audit entry and offers recomputation. Audit entries are written by a helper called from services and from authentication signals."],
        ["Data structures", "Admin classes; audit helper; configuration cache (invalidated on change)."],
        ["Tables", "skill, app_user, system_config, audit_log."],
        ["Validation and errors", "Duplicate skill or alias; deleting a skill in use is refused; weights outside range."],
        ["Security", "Accessible only to role admin; audit log append-only (no UPDATE/DELETE privilege)."],
        ["Status", "{{ok:Design complete}} {{pend:Not implemented}} {{test:Not tested}}"],
    ])

    # -------------------------------------------------------- 3.7
    d.h2("Input and Output Design")
    d.h3("Input design and validity checks")
    d.p("Validation is performed twice: in the browser for immediate feedback (HTML5 attributes, light JavaScript) and always again on the server, which is the only trusted check. {tab:inputs} lists the rules; messages are written to be corrective.")
    d.tbl(["Form", "Field", "Validation rule", "Message (example)"], [
        ["Register", "full_name", "Required; 2–100 characters; letters, spaces, hyphen, apostrophe, full stop", "Please enter your full name."],
        ["Register", "email", "Required; valid e-mail syntax; ≤ 120 characters; not already registered (case-insensitive)", "This e-mail is already registered."],
        ["Register", "password", "Django validators: minimum length 8, not entirely numeric, not common, not similar to personal data", "Password is too common."],
        ["Register", "role", "One of candidate, recruiter", "Choose a role."],
        ["Register (recruiter)", "organisation, designation", "Organisation required (existing or new name 2–120 chars); designation ≤ 80", "Enter your organisation."],
        ["Profile", "phone", "Optional; pattern `+`? and 7–15 digits, spaces or hyphens", "Enter a valid phone number."],
        ["Profile", "total_experience", "Number 0–50, one decimal", "Experience must be between 0 and 50 years."],
        ["Profile", "headline", "≤ 150 characters", "Headline is too long."],
        ["Resume upload", "file", "Extension .pdf or .docx; matching file signature; size ≤ configured limit", "Only PDF or DOCX files up to 5 MB are accepted."],
        ["Resume review", "skills", "Each skill must exist in the master", "Choose skills from the list."],
        ["Job", "title", "Required; 3–120 characters", "Enter a job title."],
        ["Job", "description", "Required; at least 50 characters", "Describe the job (at least 50 characters)."],
        ["Job", "min_experience", "Number 0–50", "Enter minimum experience in years."],
        ["Job", "employment_type", "full-time, part-time or intern", "Choose an employment type."],
        ["Job", "skills / weights", "At least one skill; no duplicates; 0 < weight ≤ 1", "Weights must be greater than 0 and at most 1."],
        ["Apply", "job, resume", "Job open; not already applied; resume belongs to the user", "You have already applied for this job."],
        ["Status change", "status", "Allowed transition only", "This status change is not allowed."],
        ["Skill master", "name, aliases", "Name 1–80 characters, unique ignoring case; aliases do not clash with any name or alias", "A skill with this name or alias exists."],
        ["Weights", "w_{1}", "Number 0 ≤ w_{1} ≤ 1", "Enter a value between 0 and 1."],
        ["Search", "keyword, filters", "Keyword ≤ 100 characters; filters from fixed lists", "Shorten the keyword."],
    ], [2.5, 2.8, 6.8, 3.9], "inputs", "Input validation rules", size=8.6)
    d.h3("Output design")
    d.tbl(["Output", "Medium", "Content", "Audience", "Layout"], [
        ["Parsed-resume summary", "Screen", "Name, contact, education, experience, skills (editable)", "Candidate", "Fig. {fig:wf_resume}"],
        ["Recommended jobs", "Screen; list report", "Job, organisation, location, score, matched / missing skills", "Candidate", "Fig. {fig:wf_jobs}"],
        ["Ranked shortlist", "Screen; PDF; CSV", "Rank, candidate, score, components, experience flag, status", "Recruiter", "Fig. {fig:wf_short}; {tab:rep_short}"],
        ["Application pipeline", "Screen; PDF; CSV", "Counts and list per status", "Recruiter", "{tab:rep_pipe}"],
        ["Skill-gap report", "Screen; PDF; CSV", "Required skills and number of applicants lacking each", "Recruiter", "{tab:rep_gap}"],
        ["Audit log", "Screen; CSV", "Time, user, action, entity, details", "Administrator", "{tab:rep_audit}"],
        ["Messages and errors", "Screen", "Success, warning, error text", "All", "Bootstrap alerts"],
    ], [3.3, 2.5, 5.2, 2.2, 2.8], "outputs", "Output design", size=8.8)

    # -------------------------------------------------------- 3.8
    d.h2("User Interface Design")
    d.p("The interface is a responsive, server-rendered Bootstrap 5 application {cite:bootstrap} with light JavaScript for validation and for the skill-chip editor. The design principles are consistency, visibility of status, prevention of errors, and recognition rather than recall.")
    d.bl([
        "**Consistency.** One navigation bar whose items depend on the role; the same placement of primary actions (right) and cancel (left); the same words for the same things (“Apply”, “Shortlist”, “Skill master”).",
        "**Coherence with the data flow.** Screen names follow the processes of the DFD: Resume (2.0), Jobs (3.0), Recommendations (5.0), Applications (6.0), Reports (7.0), Administration (8.0).",
        "**Naming conventions.** URLs are lower-case with hyphens (`/candidate/resume/upload/`); form fields use the column names of the data dictionary.",
        "**Feedback and validation.** Inline messages at the field; summary alert at the top of a form; progress text for resume processing.",
        "**Responsiveness and accessibility.** Bootstrap grid with breakpoints; labels attached to inputs; status shown by text as well as colour; keyboard-operable controls.",
    ])
    d.tbl(["Screen", "Name", "Role", "Process", "Wireframe"], [
        ["S01", "Landing page", "Public", "1.0", "–"],
        ["S02 / S03", "Register / Login", "Public", "1.0", "{fig:wf_login}"],
        ["S04", "Candidate dashboard", "Candidate", "5.0, 6.0", "{fig:wf_cdash}"],
        ["S05", "Candidate profile", "Candidate", "2.0", "–"],
        ["S06", "Resume upload and review", "Candidate", "2.0", "{fig:wf_resume}"],
        ["S07 / S08", "Job search / job detail", "Candidate", "3.0", "{fig:wf_jobs}"],
        ["S09", "Recommended jobs", "Candidate", "5.0", "{fig:wf_jobs}"],
        ["S10 / S11", "Apply confirmation / my applications", "Candidate", "6.0", "{fig:wf_track}"],
        ["S12", "Recruiter dashboard", "Recruiter", "7.0", "{fig:wf_dash}"],
        ["S13 / S14", "Job form / my jobs", "Recruiter", "3.0", "{fig:wf_post}"],
        ["S15", "Ranked applicants of a job", "Recruiter", "4.0, 6.0", "{fig:wf_short}"],
        ["S16", "Candidate detail (profile, resume, skills)", "Recruiter", "6.0", "–"],
        ["S17", "Reports", "Recruiter", "7.0", "{fig:wf_dash}"],
        ["S18 – S21", "Skill master, users, weights, audit log", "Administrator", "8.0", "{fig:wf_admin}"],
        ["S22", "Error pages (403, 404, 500)", "All", "–", "–"],
    ], [2.0, 6.2, 2.6, 2.0, 3.2], "screens", "Screen inventory", size=9.3)
    d.p("{fig:wf_login} to {fig:wf_admin} are low-fidelity **wireframes**: design drawings prepared before development. They are not screenshots and all values in them are placeholders. The screen dumps of the implemented system are pending (Chapter 7).")
    for fn, key, cap in [
        ("wf_login.png", "wf_login", "Wireframe W1 – registration and login"),
        ("wf_cand_dash.png", "wf_cdash", "Wireframe W2 – candidate dashboard"),
        ("wf_resume.png", "wf_resume", "Wireframe W3 – resume upload and parsed-resume review"),
        ("wf_jobs.png", "wf_jobs", "Wireframe W4 – job search and personalised recommendations"),
        ("wf_postjob.png", "wf_post", "Wireframe W5 – recruiter: post or edit a job"),
        ("wf_shortlist.png", "wf_short", "Wireframe W6 – recruiter: ranked candidate shortlist"),
        ("wf_tracking.png", "wf_track", "Wireframe W7 – application tracking (candidate and recruiter views)"),
        ("wf_admin.png", "wf_admin", "Wireframe W8 – administration console"),
    ]:
        d.fig(DG + fn, key, cap, 14.5)

    # -------------------------------------------------------- 3.9
    d.h2("REST API Design")
    d.p("The application layer exposes a JSON API built with Django REST Framework {cite:drf}; the server-rendered pages use the same services. Authentication is by Django session with CSRF protection, which suits a browser-based client and avoids storing tokens in JavaScript. Authorisation uses DRF permission classes; throttling is applied to the login and upload endpoints. Errors use a uniform body `{ \"detail\": \"...\", \"errors\": { \"field\": [\"...\"] } }`.")
    d.tbl(["Method", "Endpoint", "Role", "Purpose", "Main status codes"], [
        ["POST", "/api/auth/register/", "Public", "Register candidate or recruiter", "201, 400"],
        ["POST", "/api/auth/login/ · /logout/", "Public / any", "Start / end session", "200, 400, 429"],
        ["GET, PUT", "/api/candidate/profile/", "Candidate", "Read / update own profile", "200, 400, 403"],
        ["POST", "/api/resumes/", "Candidate", "Upload and parse a resume", "201, 400, 429"],
        ["GET", "/api/resumes/ · /api/resumes/{id}/", "Candidate (own); Recruiter (applicants)", "List / read resumes", "200, 403, 404"],
        ["PATCH", "/api/resumes/{id}/skills/", "Candidate", "Confirm or correct parsed skills", "200, 400, 403"],
        ["DELETE", "/api/resumes/{id}/", "Candidate", "Delete resume, file, vector and links", "204, 403"],
        ["GET", "/api/jobs/?q=&location=&type=&min_exp=", "Candidate, Recruiter", "Search open jobs / own jobs", "200"],
        ["POST", "/api/jobs/", "Recruiter", "Create a job with skills", "201, 400"],
        ["GET, PUT, PATCH", "/api/jobs/{id}/", "Recruiter (owner)", "Read / edit job", "200, 400, 403, 404"],
        ["POST", "/api/jobs/{id}/close/", "Recruiter (owner)", "Close a job", "200, 403"],
        ["GET", "/api/jobs/{id}/ranking/", "Recruiter (owner)", "Ranked applicants with components", "200, 403, 404"],
        ["GET", "/api/recommendations/", "Candidate", "Recommended jobs", "200"],
        ["POST", "/api/applications/", "Candidate", "Apply to a job (computes score)", "201, 400, 403, 409"],
        ["GET", "/api/applications/", "Candidate", "Own applications and status", "200"],
        ["PATCH", "/api/applications/{id}/status/", "Recruiter (job owner)", "Change status", "200, 400, 403"],
        ["GET", "/api/reports/jobs/{id}/shortlist/?format=json|csv|pdf", "Recruiter (owner)", "Shortlist report", "200, 403"],
        ["GET", "/api/reports/pipeline/ · /api/reports/jobs/{id}/skill-gap/", "Recruiter", "Pipeline and skill-gap reports", "200, 403"],
        ["GET, POST, PUT, DELETE", "/api/admin/skills/", "Administrator", "Skill master maintenance", "200, 201, 400, 409"],
        ["GET, PATCH", "/api/admin/users/", "Administrator", "List users; activate / deactivate; change role", "200, 400"],
        ["GET, PUT", "/api/admin/config/weights/", "Administrator", "Read / set w_{1}", "200, 400"],
        ["GET", "/api/admin/audit-log/", "Administrator", "Filtered audit log", "200"],
    ], [2.4, 5.4, 2.6, 3.7, 1.9], "api", "REST API endpoints", size=8.4)
    d.p("**Illustrative request and response** for applying to a job (field values are placeholders, not output of an implemented system):")
    d.code("""
POST /api/applications/            (Cookie: sessionid=...; X-CSRFToken: ...)
{ "job_id": 12, "resume_id": 7 }

201 Created
{ "application_id": 31, "job_id": 12, "status": "applied",
  "match_score": 00.00, "semantic_score": 0.0000, "skill_score": 0.0000,
  "matched_skills": ["..."], "missing_skills": ["..."] }

409 Conflict   { "detail": "You have already applied for this job." }
403 Forbidden  { "detail": "The resume does not belong to you." }
""")
