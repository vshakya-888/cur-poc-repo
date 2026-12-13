DG = "/agent/repos/cur-poc-repo/mcsp232-report/diagrams/"


def uc_spec(d, key, name, rows):
    d.tbl(["Item", "Description"], rows, [3.4, 12.6], key, name, size=9, first_col_bold=True, zebra=False)


def run(d):
    d.h2("Analysis Models")
    d.p("The analysis uses both the structured notations asked for by IGNOU (data flow diagrams, entity–relationship model, data dictionary, decision tables) and the object-oriented UML notation {cite:demarco, chen, booch}. All diagrams use the same names for actors, processes, data stores and entities, which are those of the approved synopsis.")

    # ---------------- DFD
    d.h3("Data flow diagram – Level 0 (context diagram)")
    d.p("The context diagram ({fig:dfd0}) shows the whole system as one process, **0**, and its data exchange with the three external entities. It is consistent with the synopsis, with one addition: the Administrator’s credentials are shown as an input, because administrators also authenticate (FR-1).")
    d.fig(DG + "dfd0.png", "dfd0", "DFD Level 0 – context diagram", 15.0)
    d.h3("Data flow diagram – Level 1")
    d.p("Level 1 ({fig:dfd1}) decomposes process 0 into eight processes, one for each module of the synopsis. The synopsis’s Level-1 diagram showed seven processes and omitted the Administrator, so its flows did not balance with the Level-0 diagram. Process **8.0 Administration** and data store **D7 Audit & Config** have therefore been added. Data stores D1–D6 are those of the synopsis. As is usual in DFDs, a store is drawn next to each process that uses it; stores with the same identifier are the same store. Flows are labelled F01–F44 and defined in the data dictionary ({tab:flows}). The diagram is on the landscape page after the two tables below.")
    d.tbl(["Process", "Name", "Module", "Summary of processing"], [
        ["1.0", "User and Authentication", "1", "Registers users, authenticates, creates sessions, enforces role checks, writes authentication events to the audit store."],
        ["2.0", "Resume Upload and Parsing", "2", "Validates the file, extracts text, entities, skills and experience, computes the embedding, stores the resume."],
        ["3.0", "Job Posting and Management", "3", "Creates, edits and closes jobs; stores required skills with weights; computes the job embedding."],
        ["4.0", "Matching and Screening Engine", "4", "Computes the composite match score for resume–job pairs and ranks applicants (decomposed in Level 2)."],
        ["5.0", "Job Recommendation", "5", "Produces an ordered list of relevant open jobs for a candidate."],
        ["6.0", "Application Tracking", "6", "Records applications, triggers scoring, manages status transitions and writes audit entries."],
        ["7.0", "Reports and Dashboard", "7", "Builds shortlist, pipeline and skill-gap reports and dashboards; exports PDF/CSV."],
        ["8.0", "Administration", "8", "Maintains the skill master, users and scoring weights; presents audit logs."],
    ], [1.5, 4.3, 1.5, 8.7], "procs", "Level-1 processes", size=9.5, align=["center", "left", "center", "left"])
    d.p("**Balancing.** The inputs and outputs of the eight Level-1 processes that cross the system boundary are exactly the flows of the context diagram ({tab:balance}).")
    d.tbl(["Level-0 flow", "Direction", "Level-1 flows"], [
        ["Candidate: credentials, profile data", "in", "F01, F07 (profile part)"],
        ["Candidate: resume file", "in", "F07"],
        ["Candidate: job applications", "in", "F27"],
        ["Candidate: recommendation request (implicit)", "in", "F26"],
        ["Candidate: parsed-resume summary, job recommendations, application status", "out", "F02, F08, F25, F28"],
        ["Recruiter: credentials; job postings with required skills; status updates; report requests", "in", "F03; F12; F29; F37"],
        ["Recruiter: ranked shortlist, pipeline, reports; confirmations", "out", "F04, F13, F36"],
        ["Administrator: credentials; skill-master, weight and user actions", "in", "F43; F38"],
        ["Administrator: session; audit-log extracts, statistics, user list", "out", "F44; F39"],
    ], [8.2, 1.6, 6.2], "balance", "Balancing of Level-0 and Level-1 flows", size=9.5)

    d.new_section(landscape=True)
    d.fig(DG + "dfd1.png", "dfd1", "DFD Level 1 – major processes, data stores and flows (stores repeated for readability)", 23.6)
    d.new_section(landscape=False)
    d.h3("Data flow diagram – Level 2 (Process 4.0)")
    d.p("Process 4.0 is the intelligence core of the system. It is decomposed ({fig:dfd2}) into five sub-processes exactly as in the synopsis; the only addition is the flow F19, which supplies the scoring weights from the configuration store, and F32, the scoring request from process 6.0.")
    d.fig(DG + "dfd2.png", "dfd2", "DFD Level 2 – decomposition of Process 4.0 (Matching and Screening Engine)", 13.6)
    d.tbl(["Sub-process", "Inputs", "Processing", "Outputs"], [
        ["4.1 Text pre-processing", "Resume text (D2); job description (D3); request (F32)", "Normalise Unicode; remove names and contact details from the scored text; tokenise; lemmatise; remove stop-words where TF-IDF is used.", "Cleaned text / tokens"],
        ["4.2 Embedding / vectorisation", "Cleaned text; stored vectors", "Use stored 384-d embeddings or generate them (chunked, mean-pooled, L2-normalised); optionally TF-IDF vectors.", "Unit-length vectors"],
        ["4.3 Weighted skill matching", "Skill sets and weights (D4)", "Map terms to canonical skill ids; compute weighted overlap of required skills present in the resume.", "weighted_skill_overlap ∈ [0, 1]"],
        ["4.4 Similarity scoring", "Vectors; skill overlap; w_{1}, w_{2} (D7)", "cosine(r, j); composite = 100 × (w_{1} × cosine + w_{2} × overlap); clamp and round.", "match_score ∈ [0, 100] and components"],
        ["4.5 Rank and shortlist", "Scores", "Sort descending with deterministic tie-breaks; select top k.", "Ranked list written to D5"],
    ], [3.0, 3.6, 6.2, 3.2], "l2proc", "Level-2 sub-processes of Process 4.0", size=9)

    # ---------------- use cases
    d.h3("Use-case model")
    d.p("{fig:usecase} shows the use cases for the three actors. Register (UC-01) and Login (UC-02) are common to all actors and are modelled with an abstract actor “User”, of which Candidate, Recruiter and Administrator are specialisations. Uploading a resume includes parsing it (UC-05), which may be followed by review of the parsed skills (UC-06). Applying to a job and viewing ranked candidates both include computing the match score (UC-11). Downloading a report (UC-17) extends the reporting use case (UC-16). The synopsis diagram had 12 use cases; this model has 21 so that every functional requirement is covered by at least one use case.")
    d.tbl(["UC", "Name", "Primary actor", "Related requirements"], [
        ["UC-01", "Register", "User (Candidate, Recruiter)", "FR-1.1, 1.2, 1.3, 1.5, 1.7"],
        ["UC-02", "Login / Logout", "User", "FR-1.4, 1.5, 1.6"],
        ["UC-03", "Build / edit profile", "Candidate", "FR-2.1"],
        ["UC-04", "Upload resume", "Candidate", "FR-2.2, 2.3, 2.4"],
        ["UC-05", "Parse resume (NLP) – included", "System", "FR-3.1–3.5, 3.7"],
        ["UC-06", "Review parsed skills – extension", "Candidate", "FR-3.6"],
        ["UC-07", "Browse / search jobs", "Candidate", "FR-4.6"],
        ["UC-08", "View recommended jobs", "Candidate", "FR-7.1–7.5, FR-11.5"],
        ["UC-09", "Apply to job", "Candidate", "FR-8.1"],
        ["UC-10", "Track application", "Candidate", "FR-8.2"],
        ["UC-11", "Compute match score – included", "System", "FR-5.1–5.4"],
        ["UC-12", "Post / edit / close job", "Recruiter", "FR-4.1–4.5"],
        ["UC-13", "View ranked candidates", "Recruiter", "FR-6.1–6.3, FR-11.1"],
        ["UC-14", "View candidate profile and resume", "Recruiter", "FR-6.2"],
        ["UC-15", "Update application status", "Recruiter", "FR-9.1, 9.2"],
        ["UC-16", "View reports / dashboard", "Recruiter", "FR-11.1–11.3, 11.6"],
        ["UC-17", "Download report (PDF/CSV) – extension", "Recruiter", "FR-11.4"],
        ["UC-18", "Manage skill master", "Administrator", "FR-10.1"],
        ["UC-19", "Manage users", "Administrator", "FR-10.2"],
        ["UC-20", "Configure scoring weights", "Administrator", "FR-10.3"],
        ["UC-21", "View audit logs", "Administrator", "FR-10.4, 10.5"],
    ], [1.6, 6.0, 4.2, 4.2], "ucsum", "Use-case summary", size=9.5)
    d.new_section(landscape=True)
    d.fig(DG + "usecase.png", "usecase", "Use-case diagram", 20.6)
    d.new_section(landscape=False)
    d.h4("Use-case specifications")
    uc_spec(d, "uc02", "Use case UC-02: Login / Logout", [
        ["Actors", "Candidate, Recruiter, Administrator (as User)"],
        ["Preconditions", "The user has an active account."],
        ["Trigger", "The user opens the login page and submits e-mail and password."],
        ["Main flow", "1. The system validates that both fields are present.\n2. The system looks up the e-mail and verifies the password against the stored salted hash.\n3. The system creates a session and redirects the user to the dashboard of his or her role.\n4. On logout the system destroys the session."],
        ["Alternative / exception flows", "2a. Unknown e-mail or wrong password: the system shows a generic “invalid credentials” message (it does not reveal which part was wrong) and records a failed-login event.\n2b. Account deactivated: access refused with a message.\n2c. Too many failed attempts from one address: the request is throttled."],
        ["Postcondition", "An authenticated session exists (or none, on failure); an authentication event is logged."],
    ])
    uc_spec(d, "uc04", "Use case UC-04: Upload resume (includes UC-05 Parse resume)", [
        ["Actor", "Candidate"],
        ["Preconditions", "The candidate is logged in and has a profile."],
        ["Trigger", "The candidate selects a file and chooses “Upload and parse”."],
        ["Main flow", "1. The system checks extension, file signature and size.\n2. The system stores the file outside the web root under a generated name.\n3. The system extracts text, entities, skills and experience (UC-05).\n4. The system generates the resume embedding.\n5. The system saves the resume and its skill links in one transaction.\n6. The system shows the parsed summary for review (UC-06)."],
        ["Alternative / exception flows", "1a. Wrong type, wrong signature or too large: error message, nothing stored.\n3a. No extractable text (image-only PDF): error message advising a text-based file, nothing stored.\n3b. Very few skills found: warning that the candidate should add skills manually.\n5a. Database error: transaction rolled back; the stored file is removed."],
        ["Postcondition", "A new resume exists and becomes the active resume if the candidate confirms it."],
    ])
    uc_spec(d, "uc08", "Use case UC-08: View recommended jobs", [
        ["Actor", "Candidate"],
        ["Preconditions", "The candidate is logged in; at least one open job exists."],
        ["Main flow", "1. The system loads the active resume vector and skills.\n2. The system selects open jobs the candidate has not applied for.\n3. The system pre-filters by cosine distance and re-ranks by the composite score.\n4. The system stores and displays the top N jobs with score, matched and missing skills."],
        ["Alternative flows", "1a. No resume: cold-start recommendation from the profile, with a notice.\n3a. No job reaches the minimum score: message “no suitable jobs at present”."],
        ["Postcondition", "RECOMMENDATION rows are created or updated for the candidate."],
    ])
    uc_spec(d, "uc09", "Use case UC-09: Apply to job (includes UC-11 Compute match score)", [
        ["Actor", "Candidate"],
        ["Preconditions", "The candidate is logged in, has a resume, and the job is open and not yet applied for."],
        ["Main flow", "1. The candidate chooses a job and a resume and confirms.\n2. The system re-checks that the job is open and that no application exists.\n3. The system computes the match score (UC-11).\n4. The system saves the application with status “applied”, the score and its components.\n5. The system confirms to the candidate."],
        ["Alternative flows", "2a. Job closed meanwhile or duplicate application: refused with an explanation.\n3a. Embedding missing: generated and stored, then scoring continues."],
        ["Postcondition", "An APPLICATION row exists with status applied."],
    ])
    uc_spec(d, "uc12", "Use case UC-12: Post / edit / close job", [
        ["Actor", "Recruiter"],
        ["Preconditions", "The recruiter is logged in and belongs to an organisation."],
        ["Main flow", "1. The recruiter enters title, description, minimum experience, location and employment type.\n2. The recruiter selects required skills from the skill master and sets a weight for each.\n3. The system validates the input.\n4. The system saves the job (status open) and computes its embedding."],
        ["Alternative flows", "3a. Missing mandatory field, weight outside (0, 1], duplicate skill: validation message.\n4a. Editing: changing title or description recomputes the embedding.\n4b. Closing: status becomes closed; the job disappears from recommendations."],
        ["Postcondition", "JOB, JOB_SKILL rows saved; audit entry written."],
    ])
    uc_spec(d, "uc13", "Use case UC-13: View ranked candidates", [
        ["Actor", "Recruiter"],
        ["Preconditions", "The job belongs to the recruiter and has at least one application."],
        ["Main flow", "1. The recruiter opens the job’s applicants.\n2. The system retrieves the applications ordered by match score (descending), ties broken by skill score, application time and resume id.\n3. The system displays rank, candidate, composite score, semantic and skill components, experience flag and status."],
        ["Alternative flows", "1a. Recruiter does not own the job: access denied (403).\n2a. Weights changed since scoring: the recruiter may request recomputation (FR-5.4)."],
        ["Postcondition", "None (read-only)."],
    ])
    uc_spec(d, "uc15", "Use case UC-15: Update application status", [
        ["Actor", "Recruiter"],
        ["Preconditions", "The application belongs to one of the recruiter’s jobs."],
        ["Main flow", "1. The recruiter selects a new status.\n2. The system verifies ownership and that the transition is permitted ({fig:state_app}).\n3. The system saves the status and writes an audit entry (user, time, old status, new status).\n4. The candidate sees the new status."],
        ["Alternative flows", "2a. Transition not permitted (for example rejected → shortlisted): refused with HTTP 400 and an explanation.\n2b. Not the owner: HTTP 403."],
        ["Postcondition", "Application status updated; audit entry exists."],
    ])
    uc_spec(d, "uc20", "Use case UC-20: Configure scoring weights", [
        ["Actor", "Administrator"],
        ["Main flow", "1. The administrator opens the scoring-weights page and enters w_{1}.\n2. The system derives w_{2} = 1 − w_{1} and validates 0 ≤ w_{1} ≤ 1.\n3. The system saves the weights in the configuration store with the administrator’s id and time, and writes an audit entry."],
        ["Alternative flows", "2a. Value outside [0, 1] or non-numeric: validation message.\n3a. After saving, the system offers recomputation of stored scores (FR-5.4)."],
        ["Postcondition", "New weights apply to all subsequent scoring."],
    ])
    uc_spec(d, "uc18", "Use case UC-18: Manage skill master", [
        ["Actor", "Administrator"],
        ["Main flow", "1. The administrator adds, edits or deletes a skill (name, category, aliases).\n2. The system checks uniqueness of the name (case-insensitive) and that no alias duplicates another skill’s name or alias.\n3. The system saves the change and rebuilds the in-memory phrase matcher at the next parse."],
        ["Alternative flows", "3a. Deleting a skill that is referenced by resumes or jobs: the system refuses and offers deactivation instead."],
        ["Postcondition", "SKILL table updated; audit entry written."],
    ])

    # ---------------- activity
    d.h3("Activity diagram")
    d.p("{fig:activity} shows the end-to-end workflow with three swim-lanes: from a candidate’s resume upload, through parsing and application, to the recruiter’s ranked review and status update. The decision “File valid?” is the first validation gate of UC-04.")
    d.fig(DG + "activity.png", "activity", "Activity diagram – resume upload, application, scoring and status update", 14.0)

    # ---------------- sequence
    d.h3("Sequence diagrams")
    d.p("{fig:seq_upload} traces a resume upload through the browser, the Django view (REST layer), the parser, the embedding service and the database. {fig:seq_apply} traces an application, the scoring step, the recruiter’s ranking query and a status change. Numbers show message order.")
    d.fig(DG + "seq_upload.png", "seq_upload", "Sequence diagram – resume upload and parsing", 15.3)
    d.fig(DG + "seq_apply.png", "seq_apply", "Sequence diagram – apply to job, scoring, ranking and status update", 15.3)

    # ---------------- state
    d.h3("State diagrams")
    d.p("Two entities have a life cycle: the application ({fig:state_app}) and the resume ({fig:state_res}). The legal status transitions are also given as a decision table in Sec. 2.7.10.")
    d.fig(DG + "state_application.png", "state_app", "State diagram – application status lifecycle", 15.3)
    d.fig(DG + "state_resume.png", "state_res", "State diagram – resume processing lifecycle", 15.3)

    # ---------------- class
    d.h3("Class diagrams")
    d.p("The domain model ({fig:class_domain}) shows the persistent classes and their associations; it corresponds one-to-one with the tables of Sec. 3.4. The service model ({fig:class_services}) shows the main behavioural classes of the intelligence layer. The two similarity backends implement a common interface so that TF-IDF and sentence embeddings can be exchanged without changing the matching engine (the Strategy pattern {cite:gamma}).")
    d.fig(DG + "class_services.png", "class_services", "Class diagram – service classes of the intelligence layer", 15.0)
    d.new_section(landscape=True)
    d.fig(DG + "class_domain.png", "class_domain", "Class diagram – domain model (persistent classes)", 24.0)
    d.new_section(landscape=False)

    # ---------------- ER
    d.h3("Entity–relationship model")
    d.p("{fig:er_chen} is the conceptual ER diagram in Chen’s notation {cite:chen} with cardinalities. It uses the eleven entities of the synopsis. APPLICATION and RECOMMENDATION are shown as associative entities (double boxes) because each is both an entity with its own attributes and the resolution of a many-to-many relationship between CANDIDATE_PROFILE and JOB. SKILL participates in two many-to-many relationships whose associative tables are JOB_SKILL and RESUME_SKILL. The physical ER diagram with all attributes and keys is {fig:er_physical} in Sec. 3.4.")
    d.tbl(["No.", "Relationship", "Entities", "Cardinality", "Participation and notes"], [
        ["R1", "has", "USER – CANDIDATE_PROFILE", "1 : 1", "Every candidate profile belongs to exactly one user whose role is candidate."],
        ["R2", "employs", "USER – RECRUITER", "1 : 1", "Every recruiter record belongs to exactly one user whose role is recruiter."],
        ["R3", "belongs_to", "RECRUITER – ORGANIZATION", "M : 1", "A recruiter works for one organisation; an organisation has many recruiters."],
        ["R4", "posts", "RECRUITER – JOB", "1 : M", "A job is posted by exactly one recruiter; a recruiter posts many jobs."],
        ["R5", "uploads", "CANDIDATE_PROFILE – RESUME", "1 : M", "A candidate may hold several resumes."],
        ["R6", "lists", "RESUME – SKILL", "M : N", "Resolved by RESUME_SKILL (attribute: proficiency)."],
        ["R7", "requires", "JOB – SKILL", "M : N", "Resolved by JOB_SKILL (attribute: weight)."],
        ["R8", "applies_for", "CANDIDATE_PROFILE – JOB", "M : N", "Resolved by APPLICATION (match_score, status, applied_at); each application also references the RESUME used."],
        ["R9", "recommended_for", "CANDIDATE_PROFILE – JOB", "M : N", "Resolved by RECOMMENDATION (score, generated_at)."],
        ["R10 *", "acts", "USER – AUDIT_LOG", "1 : M (optional)", "Design addition: every audit entry may reference the acting user."],
        ["R11 *", "updated_by", "USER – SYSTEM_CONFIG", "1 : M (optional)", "Design addition: configuration entries record who changed them."],
    ], [1.1, 2.4, 4.6, 2.0, 5.9], "erel", "Relationships of the ER model (* = design addition)", size=9)

    d.new_section(landscape=True)
    d.fig(DG + "er_chen.png", "er_chen", "Conceptual ER diagram with cardinalities (Chen notation)", 23.6)
    d.new_section(landscape=False)
    # ---------------- process specs
    d.h3("Process specifications")
    d.p("**Structured English – Process 6.0, change application status.**")
    d.code("""
GET application A and its job J
IF user is not authenticated THEN reject (redirect to login)
ELSE IF user.role is not 'recruiter' OR J.recruiter is not user's recruiter record THEN
    reject with 403 Forbidden
ELSE IF (A.status, requested_status) is not in ALLOWED_TRANSITIONS THEN
    reject with 400 Bad Request (invalid transition)
ELSE
    BEGIN TRANSACTION
        old_status = A.status
        A.status = requested_status
        write audit entry (user, 'status_change', 'application', A.id, old_status -> requested_status)
    COMMIT
    confirm to recruiter
END IF
""")
    d.p("**Decision table – application status change.** C1: user is the job’s recruiter; C2: transition is allowed by the state diagram. Y = yes, N = no, – = not relevant.")
    d.tbl(["Rule", "C0: authenticated", "C1: job’s recruiter", "C2: transition allowed", "Action"], [
        ["1", "N", "–", "–", "Redirect to login"],
        ["2", "Y", "N", "–", "Reject: 403 Forbidden"],
        ["3", "Y", "Y", "N", "Reject: 400 invalid transition"],
        ["4", "Y", "Y", "Y", "Update status; write audit entry; confirm"],
    ], [1.4, 3.2, 3.2, 3.6, 4.6], "dectab", "Decision table for the status-change rule", size=9.5, align=["center", "center", "center", "center", "left"])
    d.p("**Permitted transitions:** applied → shortlisted; applied → rejected; shortlisted → interview; shortlisted → rejected; interview → rejected. All other pairs are refused.")
    d.p("**Structured English – Process 4.4 and 4.5, match score and ranking.**")
    d.code("""
FUNCTION match_score(resume R, job J, w1, w2)
    S_sem  = max(0, dot(R.embedding, J.embedding))          # both vectors have unit length
    total  = sum of weight(s) for every required skill s of J
    hit    = sum of weight(s) for every required skill s of J that is also a skill of R
    WSO    = hit / total   (0 if total = 0)
    score  = 100 * (w1 * S_sem + w2 * WSO)
    RETURN round(min(100, max(0, score)), 2), S_sem, WSO
END FUNCTION

FUNCTION rank(applications, k)
    SORT by score DESC, then WSO DESC, then applied_at ASC, then resume_id ASC
    RETURN first k entries
END FUNCTION
""")

    # ---------------- data dictionary
    d.h2("Data Dictionary")
    d.p("The data dictionary explains each data store, entity and data flow of the models above, as required by the IGNOU assessment guidelines {cite:ignou}. Attribute-level definitions (type, size, key and constraint) are given with the table specifications in Sec. 3.4.3.")
    d.h3("Data stores")
    d.tbl(["Store", "Name", "Contents (tables)", "Written by", "Read by"], [
        ["D1", "User", "USER, CANDIDATE_PROFILE, RECRUITER, ORGANIZATION", "1.0, 8.0", "1.0, 8.0"],
        ["D2", "Resume", "RESUME (text, embedding, experience, file path)", "2.0", "4.0, 5.0"],
        ["D3", "Job", "JOB (including embedding)", "3.0", "3.0, 4.0, 5.0, 6.0, 7.0"],
        ["D4", "Skill", "SKILL, JOB_SKILL, RESUME_SKILL", "2.0, 3.0, 8.0", "2.0, 3.0, 4.0, 5.0, 7.0, 8.0"],
        ["D5", "Application", "APPLICATION (scores, status)", "4.0, 6.0", "6.0, 7.0"],
        ["D6", "Recommendation", "RECOMMENDATION", "5.0", "5.0"],
        ["D7 *", "Audit & Config", "AUDIT_LOG, SYSTEM_CONFIG (weights, model id)", "1.0, 6.0, 8.0", "4.0, 8.0"],
    ], [1.2, 2.6, 6.2, 2.8, 3.2], "stores", "Data stores (* = design addition)", size=9.5)
    d.h3("Entities")
    d.tbl(["Entity", "Description", "Identifier"], [
        ["USER", "A person who can log in; has a role (candidate, recruiter, admin).", "user_id"],
        ["CANDIDATE_PROFILE", "Professional profile of a candidate user.", "candidate_id"],
        ["ORGANIZATION", "A hiring organisation.", "org_id"],
        ["RECRUITER", "Profile of a recruiter user, linked to an organisation.", "recruiter_id"],
        ["JOB", "A vacancy with description, required experience and status.", "job_id"],
        ["RESUME", "An uploaded resume with parsed text, embedding and experience.", "resume_id"],
        ["SKILL", "A canonical skill in the skill master, with category and aliases.", "skill_id"],
        ["JOB_SKILL", "A required skill of a job with an importance weight.", "(job_id, skill_id)"],
        ["RESUME_SKILL", "A skill found in a resume with a proficiency label.", "(resume_id, skill_id)"],
        ["APPLICATION", "A candidate’s application to a job with a resume, score and status.", "application_id"],
        ["RECOMMENDATION", "A job recommended to a candidate with its score.", "recommendation_id"],
        ["AUDIT_LOG *", "Append-only record of important actions.", "log_id"],
        ["SYSTEM_CONFIG *", "Key–value configuration (scoring weights, model identifier).", "config_key"],
    ], [3.8, 9.2, 3.0], "entdict", "Entity dictionary (* = design addition)", size=9.5)
    d.h3("Data flows")
    flows = [
        ["F01", "Candidate → 1.0", "Registration data (name, e-mail, password, role); login credentials"],
        ["F02", "1.0 → Candidate", "Login result, session, role-specific menu"],
        ["F03", "Recruiter → 1.0", "Registration data with organisation and designation; login credentials"],
        ["F04", "1.0 → Recruiter", "Login result, session"],
        ["F05", "1.0 ↔ D1", "User, profile, recruiter and organisation records (read / write)"],
        ["F06", "1.0 → D7", "Authentication events (login, logout, failure)"],
        ["F07", "Candidate → 2.0", "Resume file (PDF/DOCX); profile details"],
        ["F08", "2.0 → Candidate", "Parsed-resume summary (skills, qualification, experience) or error message"],
        ["F09", "D4 → 2.0", "Skill master: names, categories, aliases"],
        ["F10", "2.0 → D2", "file_path, parsed_text, embedding, total_experience"],
        ["F11", "2.0 → D4", "Resume–skill links with proficiency"],
        ["F12", "Recruiter → 3.0", "Job details; required skills with weights"],
        ["F13", "3.0 → Recruiter", "Confirmation or validation errors"],
        ["F14", "3.0 → D3", "Job record and job embedding"],
        ["F15", "3.0 ↔ D4", "Skill-master look-ups; job–skill links"],
        ["F16", "D2 → 4.0", "Resume text, embedding, skills"],
        ["F17", "D3 → 4.0", "Job text, embedding, required skills with weights"],
        ["F18", "D4 → 4.0", "Skill sets, aliases and weights"],
        ["F19", "D7 → 4.0", "Scoring weights w_{1}, w_{2}; model identifier"],
        ["F20", "4.0 → D5", "match_score, semantic_score, skill_score, rank"],
        ["F21", "D2 → 5.0", "Candidate resume embedding and skills"],
        ["F22", "D3 → 5.0", "Open jobs and job embeddings"],
        ["F23", "D4 → 5.0", "Skills and weights"],
        ["F24", "5.0 → D6", "Recommendations (candidate, job, score, time)"],
        ["F25", "5.0 → Candidate", "Ranked job recommendations with matched / missing skills"],
        ["F26", "Candidate → 5.0", "Request for recommendations"],
        ["F27", "Candidate → 6.0", "Application (job, resume)"],
        ["F28", "6.0 → Candidate", "List of own applications with status"],
        ["F29", "Recruiter → 6.0", "Status update for an application"],
        ["F30", "6.0 ↔ D5", "Application records"],
        ["F31", "6.0 → D7", "Audit entries for status changes"],
        ["F32", "6.0 → 4.0", "Scoring request (resume id, job id)"],
        ["F33", "D5 → 7.0", "Applications with scores and status"],
        ["F34", "D3 → 7.0", "Job data"],
        ["F35", "D4 → 7.0", "Skill data for skill-gap analysis"],
        ["F36", "7.0 → Recruiter", "Shortlist, pipeline, skill-gap report, dashboard; PDF/CSV files"],
        ["F37", "Recruiter → 7.0", "Report request and parameters"],
        ["F38", "Administrator → 8.0", "Skill-master changes, weight changes, user actions"],
        ["F39", "8.0 → Administrator", "Audit-log extracts, statistics, user list"],
        ["F40", "8.0 ↔ D4", "Skill master"],
        ["F41", "8.0 ↔ D1", "User records"],
        ["F42", "8.0 ↔ D7", "Configuration and audit records"],
        ["F43", "Administrator → 1.0", "Login credentials"],
        ["F44", "1.0 → Administrator", "Login result, session"],
    ]
    d.tbl(["Flow", "From → To", "Data elements"], flows, [1.3, 4.0, 10.7], "flows", "Data-flow dictionary", size=9, align=["center", "left", "left"])
