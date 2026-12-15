W = [2.9, 7.1, 6.0]
HDR = ["Test ID", "Objective, input and precondition", "Expected result"]


def tcs(d, key, title, rows, prefix):
    out = [[f"{prefix}-{i:02d}", obj, exp] for i, (obj, exp) in enumerate(rows, 1)]
    d.tbl(HDR, out, W, key, title, size=8.6)


def tcs_named(d, key, title, rows):
    d.tbl(HDR, [[i, obj, exp] for i, obj, exp in rows], W, key, title, size=8.6)


def run(d):
    d.chapter("Testing")
    d.p("This chapter specifies how the system is to be verified: the testing objectives, techniques and plan, the test cases for each level with the result each must produce, and the protocol for evaluating the quality of the match score. The expected results are derived from the requirements (Chapter 2) and the design (Chapter 3). The extent to which the test cases have been executed is stated in Sec. 5.8.")

    d.h2("Testing Objectives and Principles")
    d.p("Testing aims to show that the system meets its specification, to find defects as early as possible, and to give evidence of quality in terms of correctness, reliability, usability, maintainability, efficiency and portability, which are the criteria named in the IGNOU assessment guidelines {cite:ignou}. The principles followed are those of Myers et al. {cite:myers}: tests are designed from the requirements before the code is written; each test states its expected result in advance; tests are repeatable and automated wherever possible; and a test that finds no defect is not proof that none exists.")

    d.h2("Testing Techniques and Strategies")
    d.tbl(["Level", "Scope", "Technique", "Tools (planned)", "Responsible"], [
        ["Unit", "One function, class or constraint in isolation (pure scoring functions, parser steps, permission classes, model constraints)", "White-box (statement and branch coverage) plus black-box: equivalence partitioning and boundary-value analysis", "Django `TestCase`, `unittest`, DRF `APITestCase`; `coverage.py`", "Student"],
        ["Integration", "Interaction of two or more modules through their real interfaces and the database", "Incremental, bottom-up in the order of the increments (Sec. 2.4)", "Same, with a PostgreSQL 16 + pgvector test database", "Student"],
        ["System", "The complete system through the user interface and API: end-to-end scenarios, security, performance, usability, compatibility", "Black-box scenario testing; decision-table and state-transition testing; exploratory testing", "Django test client, browser, `curl`, simple timing scripts", "Student"],
        ["Acceptance", "Demonstration against the SRS to the guide", "Requirement-by-requirement walk-through", "Traceability matrix (Appendix B)", "Student with guide"],
        ["Regression", "Re-run of all automated tests after each change", "Automated suite run before every commit", "Test runner; Git hooks (optional)", "Student"],
    ], [1.8, 4.6, 4.4, 3.4, 1.8], "levels", "Testing levels and techniques", size=8.8)
    d.p("**Black-box techniques.** *Equivalence partitioning* divides each input into classes that should behave alike (for example, valid and invalid file types); *boundary-value analysis* tests at the edges (weight 0, 0.01, 1.00, 1.01; file size at and above the limit); *decision tables* and *state-transition tests* cover the status-change rule (Sec. 2.7.10) and the access matrix (Sec. 6.3). **White-box techniques.** Statement and branch coverage will be measured for the scoring, experience and permission modules, where the logic is concentrated.".replace("*Equivalence partitioning*", "~~Equivalence partitioning~~").replace("*boundary-value analysis*", "~~boundary-value analysis~~").replace("*decision tables*", "~~decision tables~~").replace("*state-transition tests*", "~~state-transition tests~~"))

    d.h2("Test Plan")
    d.tbl(["Item", "Plan"], [
        ["Scope", "All eight modules and the requirements FR-1 to FR-11 and NFR-1 to NFR-13."],
        ["Test environment", "Reference machine of Sec. 1.7 (to be recorded precisely in the test report: CPU, RAM, OS, Python, PostgreSQL and library versions); PostgreSQL 16 with pgvector; a separate test database created and destroyed by the test runner."],
        ["Test data", "Synthetic resumes and jobs with known content; a small consented or synthetic labelled set for ranking quality (Appendix D). No real personal data without consent."],
        ["Entry criteria", "The increment compiles and migrates; unit tests of the increment are written; test data available."],
        ["Exit criteria", "All must-have (M) requirement tests executed; no open defect of severity “critical” or “major”; automated suite passes; results recorded. Coverage target: at least 80 % statement coverage of the scoring, experience, state-machine and permission modules."],
        ["Schedule", "Unit tests during activities D–G; integration and system tests in activity H (2 weeks, Sec. 2.5.4)."],
        ["Defect severity", "Critical: data loss, security breach, system unusable. Major: a must-have requirement fails. Minor: workaround exists. Cosmetic: presentation only."],
        ["Deliverables", "Test case specification (this chapter), test execution log, defect log, test summary report (IEEE 829 style {cite:ieee829})."],
    ], [3.4, 12.6], "testplan", "Test plan", size=9.3, first_col_bold=True)

    d.h2("Unit Test Cases")
    d.p("{tab:ut1} to {tab:ut8} give the unit test cases by module. Identifiers are TC-UNIT-Mx-nn. Numeric expectations are computed from the formulas of Chapter 3.")
    tcs(d, "ut1", "Unit test cases – Module 1 (User Management and Authentication)", [
        ("Register a candidate with valid name, new e-mail and a strong password.", "User row with role candidate and a CandidateProfile is created; the stored password hash differs from the plain password."),
        ("Register with an e-mail that exists in a different letter case.", "Rejected with a field error; no new row."),
        ("Register with the password “12345678”.", "Rejected by the password validators; message lists the failed rule."),
        ("Register as a recruiter without an organisation.", "Rejected; message “Enter your organisation”."),
        ("Log in with correct credentials.", "Session created; redirect to the dashboard of the user’s role."),
        ("Log in with a wrong password.", "Generic “invalid credentials” message; no session; failed-login audit entry."),
        ("Log in with a deactivated account.", "Access refused with a message."),
        ("A candidate calls a recruiter-only view.", "HTTP 403."),
    ], "TC-UNIT-M1")
    tcs(d, "ut2", "Unit test cases – Module 2 (Resume Upload and Parsing)", [
        ("Validate a well-formed PDF below the size limit.", "No exception."),
        ("Validate a file named .pdf whose first bytes are not “%PDF-”.", "ResumeError (invalid PDF)."),
        ("Validate a file larger than the limit (boundary: limit and limit + 1 byte).", "Limit accepted; limit + 1 rejected."),
        ("Validate a .docx that is not a ZIP or lacks word/document.xml.", "ResumeError (invalid DOCX)."),
        ("Extract text from a text-based PDF containing a known sentence.", "Returned text contains the sentence."),
        ("Extract text from an image-only PDF.", "NoTextError."),
        ("Clean text containing “devel-\\nopment”, a non-breaking space and a bullet glyph.", "“development”, normal space, “- ”."),
        ("Experience: single range “Jan 2018 – Dec 2019”.", "2.0 years."),
        ("Experience: overlapping ranges “Jan 2018 – Dec 2019” and “Jun 2019 – Dec 2020”.", "Union Jan 2018 – Dec 2020 = 36 months → 3.0 (overlap counted once)."),
        ("Experience: range ending in “Present” with the date supplied as a parameter.", "Months computed up to the supplied date."),
        ("Skills: text “experience in machine-learning and PostgreSQL”; alias “machine-learning” defined.", "Skill ids of Machine Learning and PostgreSQL returned; no duplicates."),
        ("Skills: the word “Cloud” with a skill “C” defined as a two-letter alias.", "No match for “C” (short aliases are case-sensitive and section-restricted)."),
        ("Segment a text with headings Education / Experience / Skills.", "Each section contains the correct lines."),
        ("Persistence failure injected after the Resume row is created.", "No Resume or ResumeSkill rows remain; stored file deleted."),
        ("Embedding of a 1,000-word text.", "Vector length 384 and Euclidean norm 1 within 10^{-5}."),
        ("Identity stripping of text containing e-mail, phone and a “Date of birth” line.", "None of these appear in the output."),
        ("Edit the candidate profile with phone “abc” and, separately, experience 51 (boundary: 50 and 51).", "Phone rejected; 50 accepted, 51 rejected (FR-2.1)."),
        ("Contact extraction from a resume that contains one e-mail address and one phone number.", "Exactly that e-mail and phone are returned (FR-3.2)."),
        ("Education extraction from text containing “B.Sc” and “MCA”.", "Highest level found, Master’s, is returned (FR-3.3)."),
        ("A candidate uploads two resumes, then applies with the older one.", "The newer resume is the active one; applying with either of the candidate’s own resumes is accepted (FR-2.3)."),
        ("On the review screen, remove one parsed skill, add one skill from the master, and try to add a skill that is not in the master.", "Removal and addition are saved; the non-master skill is rejected (FR-3.6)."),
    ], "TC-UNIT-M2")
    tcs(d, "ut3", "Unit test cases – Module 3 (Job Posting and Management)", [
        ("Create a job with valid fields and one skill of weight 0.8.", "Job saved with status open; embedding of length 384; JobSkill saved."),
        ("Weights 0, 0.01, 1.00, 1.01 (boundary values).", "0 and 1.01 rejected; 0.01 and 1.00 accepted."),
        ("Attach the same skill twice.", "Rejected (duplicate)."),
        ("Edit the description of a job.", "Embedding is recomputed and differs from the previous one."),
        ("Close a job.", "Status closed; absent from the open-job search."),
        ("Recruiter B edits recruiter A’s job.", "HTTP 403; job unchanged."),
        ("Search with keyword and location filters on a fixture of ten jobs.", "Exactly the matching open jobs are returned."),
    ], "TC-UNIT-M3")
    tcs_named(d, "ut4", "Unit test cases – Module 4 (Matching and Screening Engine)", [
        ("TC-UNIT-M4-01", "cosine_similarity of two identical unit vectors.", "1.0"),
        ("TC-UNIT-M4-02", "cosine_similarity of orthogonal vectors; of opposite vectors.", "0.0 in both cases (negative values are clipped)."),
        ("TC-UNIT-M4-03", "cosine_similarity with a zero vector.", "0.0; no exception."),
        ("TC-UNIT-M4-04", "weighted_skill_overlap with all required skills present.", "1.0; missing list empty."),
        ("TC-UNIT-M4-05", "Determinism: call match_score twice with the same inputs, and once in a fresh process.", "Identical ScoreResult each time."),
        ("TC-UNIT-M4-06", "weighted_skill_overlap with no required skill present.", "0.0; all required skills listed as missing, heaviest first."),
        ("TC-UNIT-M4-07", "Required {1: 0.9, 2: 0.8, 3: 0.6, 4: 0.7, 5: 0.3}; have {1, 2, 3}.", "WSO = 2.3 / 3.3 = 0.6970 (±0.0001); matched (1, 2, 3); missing (4, 5)."),
        ("TC-UNIT-M4-08", "Multiply all weights of the previous case by 2.", "WSO unchanged (scale invariance)."),
        ("TC-UNIT-M4-09", "match_score with w1 = 1 and with w1 = 0 on a fixed pair.", "Equals 100 × S_{sem} and 100 × WSO respectively."),
        ("TC-UNIT-M4-10", "Resume identical to the job (same vector, all skills).", "100.00."),
        ("TC-UNIT-M4-11", "w1 = −0.1 and w1 = 1.1.", "ValueError."),
        ("TC-UNIT-M4-12", "Two applications with equal score but different skill score, time, resume id.", "Order: higher skill score, then earlier time, then lower resume id."),
        ("TC-UNIT-M4-13", "Rounding of a raw value 70.845 to two decimals.", "70.85 (half-up)."),
        ("TC-UNIT-M4-14", "TF-IDF backend on two short texts.", "Similarity in [0, 1]; both vectors have unit length; identical texts give 1.0."),
        ("TC-UNIT-M4-15", "Experience flag: resume with 3.0 years against minimum 2.0; resume with 1.5 years against minimum 2.0.", "Flag true and false respectively; the match score is identical with and without the flag (FR-6.3)."),
    ])
    tcs(d, "ut5", "Unit test cases – Module 5 (Job Recommendation Engine)", [
        ("Candidate with a resume; fixture of open, closed and already-applied jobs.", "Only open jobs not yet applied for are listed."),
        ("Ordering of the result.", "Descending score; ties by skill score, then job id."),
        ("Candidate without a resume.", "List from profile text; “cold start” notice flag set."),
        ("Run recommend twice for the same candidate.", "No duplicate rows (unique constraint); generated_at updated."),
        ("All jobs below the minimum score.", "Empty list and explanatory message."),
        ("Pre-filter returns fewer than N jobs (mocked).", "Exact scan is used and the full list is returned."),
        ("A candidate saves a new active resume, and a new relevant job is opened.", "The candidate’s recommendations are regenerated and include the new job (FR-7.5)."),
    ], "TC-UNIT-M5")
    tcs(d, "ut6", "Unit test cases – Module 6 (Application Tracking)", [
        ("Apply to an open job with the candidate’s own resume.", "Application created; status applied; scores stored."),
        ("Apply twice to the same job.", "Second call refused (duplicate); one row."),
        ("Apply to a closed job.", "Refused (job_closed)."),
        ("Apply with another candidate’s resume.", "Refused (foreign_resume); the database foreign key would also refuse."),
        ("Transitions applied → shortlisted and shortlisted → interview by the job’s recruiter.", "Accepted; audit entries written."),
        ("Transition rejected → shortlisted.", "HTTP 400 invalid transition; status unchanged."),
        ("Status change by a recruiter who does not own the job; by a candidate.", "HTTP 403 in both cases; no audit entry for a status change."),
    ], "TC-UNIT-M6")
    tcs(d, "ut7", "Unit test cases – Module 7 (Reports and Dashboard)", [
        ("Shortlist report on a fixture with five applications.", "Rows in descending score; ranks 1–5; columns as specified."),
        ("Pipeline report on the same fixture.", "Counts per status equal the fixture counts."),
        ("Skill-gap report on the fixture.", "For each required skill, the count of applicants lacking it is correct."),
        ("CSV export of a report with commas and quotes in text.", "Header present; row count correct; values correctly quoted; UTF-8."),
        ("PDF export.", "File begins with “%PDF”; contains the job title."),
        ("Report for a job owned by another recruiter.", "HTTP 403."),
        ("Recruiter dashboard on the same fixture.", "Counters of open jobs, applications, shortlisted and interview equal the fixture counts (FR-11.6)."),
    ], "TC-UNIT-M7")
    tcs(d, "ut8", "Unit test cases – Module 8 (Administration)", [
        ("Add a skill with aliases; add another whose name equals the first in a different case.", "First accepted; second rejected."),
        ("Add a skill whose alias equals another skill’s name.", "Rejected."),
        ("Delete a skill referenced by a resume or job.", "Refused; deactivation offered."),
        ("Set w1 = 0.65.", "Stored; w2 shown as 0.35; audit entry written."),
        ("Set w1 = 1.2 and w1 = “abc”.", "Both rejected; configuration unchanged."),
        ("Attempt UPDATE and DELETE on audit_log with the application database role.", "Permission denied; the UI has no edit or delete function."),
        ("Deactivate a user, then try to log in.", "Login refused."),
    ], "TC-UNIT-M8")

    d.h2("Integration Test Cases")
    tcs_named(d, "it", "Integration test cases", [
        ("TC-INT-01", "Register → log in → complete profile → upload resume (Modules 1 and 2).", "Rows in app_user, candidate_profile, resume, resume_skill; parsed summary displayed."),
        ("TC-INT-02", "Administrator adds an alias; candidate uploads a resume that uses it (Modules 8 and 2).", "The alias is recognised after the matcher cache is rebuilt."),
        ("TC-INT-03", "Upload with a forced database failure (Modules 2, file store).", "No database rows and no stored file remain."),
        ("TC-INT-04", "Recruiter creates a job; candidate searches (Modules 3 and 1).", "Embedding stored; job appears in the candidate’s search."),
        ("TC-INT-05", "Candidate applies (Modules 6 and 4).", "Application stored with match score and components equal to a direct call of the scoring function."),
        ("TC-INT-06", "Administrator changes w1, requests recomputation (Modules 8 and 4).", "Stored scores change as the formula predicts; ranking updated; audit entry present."),
        ("TC-INT-07", "Recruiter changes an application status (Modules 6 and 8).", "Status updated and an audit entry with old and new status exists."),
        ("TC-INT-08", "Recruiter closes a job (Modules 3, 5, 6).", "Job disappears from recommendations; new applications refused."),
        ("TC-INT-09", "Candidate deletes a resume that is used in an application (Modules 2 and 6).", "File, text, vector and skill links removed; application kept with resume reference NULL and candidate intact."),
        ("TC-INT-10", "Statuses change; reports are generated (Modules 6 and 7).", "Pipeline and shortlist reports reflect the new statuses."),
        ("TC-INT-11", "Each role requests every URL of the access matrix of Sec. 6.3.", "Responses equal the matrix (allow or 403 / redirect)."),
        ("TC-INT-12", "Embedding model identifier changed in the configuration.", "Stored vectors are flagged stale; the recomputation job regenerates them; scores recomputed."),
    ])

    d.h2("System Test Cases")
    tcs_named(d, "st_func", "System test cases – functional scenarios", [
        ("TC-SYS-F1", "Candidate journey: register, upload resume, review skills, view recommendations, apply, track status.", "Every step succeeds; the status shown equals the recruiter’s last update."),
        ("TC-SYS-F2", "Recruiter journey: register with organisation, post job with weighted skills, view ranked applicants, update status, export CSV and PDF.", "All steps succeed; exported files match the screen."),
        ("TC-SYS-F3", "Administrator journey: log in, add skills, set weights, view audit log.", "Changes take effect and are audited."),
        ("TC-SYS-F4", "Five candidates apply to one job.", "Ranked list order equals the order of the stored scores."),
        ("TC-SYS-F5", "The same resume content supplied as PDF and as DOCX.", "Extracted skill sets are the same (differences listed and explained)."),
        ("TC-SYS-F6", "Resume says “ML”; job requires “Machine Learning” (alias defined).", "The skill counts as matched."),
        ("TC-SYS-F7", "Resume mentions “deep learning”; compare two jobs, one requiring “neural networks” and one unrelated.", "The semantic component for the related job is higher than for the unrelated job."),
        ("TC-SYS-F8", "Score of a resume–job pair seen in recommendations and later in the recruiter’s ranking.", "The two values are equal."),
    ])
    tcs_named(d, "st_nonf", "System test cases – performance, reliability, usability, compatibility, privacy", [
        ("TC-SYS-P1", "Score and rank 500 applicants of one job (NFR-1). Ten runs after warm-up; record median and 95th percentile.", "Proposed target ≤ 5 s."),
        ("TC-SYS-P2", "Upload and parse a typical two-page resume (NFR-2). Ten runs.", "Proposed target ≤ 15 s."),
        ("TC-SYS-P3", "Recommendations over 1,000 open jobs, with exact scan and with HNSW (NFR-3).", "Proposed target ≤ 3 s; recall of the index versus exact search reported."),
        ("TC-SYS-R1", "Score the same pair ten times across restarts (NFR-9).", "Identical results."),
        ("TC-SYS-U1", "Open the main screens at widths 360, 768 and 1366 px (NFR-6).", "No horizontal scrolling or overlapping controls."),
        ("TC-SYS-U2", "Walk-through by three users who have not seen the system: upload and apply.", "Tasks completed without help; observations recorded."),
        ("TC-SYS-C1", "Run the application on Ubuntu 24.04 and Windows 11; latest Chrome, Firefox and Edge (NFR-11).", "Functions identical."),
        ("TC-SYS-PR1", "Candidate deletes a resume (NFR-12).", "File, text, vector and links are gone; confirmed by inspection of the file store and database."),
    ])
    tcs_named(d, "st_sec", "System test cases – security", [
        ("TC-SEC-01", "SQL injection strings (e.g. ' OR 1=1 --) in search, login and form fields.", "No additional data returned; no database error text shown."),
        ("TC-SEC-02", "Job title `<script>alert(1)</script>` saved and displayed.", "Rendered as text; no script runs."),
        ("TC-SEC-03", "POST without a CSRF token.", "HTTP 403."),
        ("TC-SEC-04", "Candidate requests recruiter ranking and administrator endpoints.", "HTTP 403."),
        ("TC-SEC-05", "Candidate A requests candidate B’s resume or applications by id (IDOR).", "HTTP 403 or 404."),
        ("TC-SEC-06", "Upload an executable renamed .pdf; an oversized file; a file named ../../x.pdf.", "First two rejected; third stored under a generated name inside the media directory."),
        ("TC-SEC-07", "Inspect the password column after registration.", "A salted hash with an algorithm prefix; never the password."),
        ("TC-SEC-08", "Inspect cookies under HTTPS; log out and re-use the old session id.", "Secure and HttpOnly flags set; old session rejected."),
        ("TC-SEC-09", "Request the site over HTTP; inspect response headers.", "Redirect to HTTPS; HSTS and X-Content-Type-Options present."),
        ("TC-SEC-10", "Repeated failed logins from one address.", "Throttled (HTTP 429) after the configured limit."),
        ("TC-SEC-11", "Application database role attempts UPDATE / DELETE on audit_log.", "Permission denied."),
        ("TC-SEC-12", "Guess a direct URL of a stored resume file.", "Not served (404 / 403); only the authorised download view works."),
    ])

    d.h2("Evaluation of Match Quality – Protocol")
    d.p("Passing functional tests shows that the formula is **implemented correctly**; it does not show that the scores are **useful**. Whether the score ranks candidates in line with human judgement is an empirical question, and the literature notes the lack of ground truth in this field {cite:bhatia, raghavan}. The protocol below is the method by which that question is to be answered once the system is running.")
    d.tbl(["Element", "Design"], [
        ["Questions", "(Q1) Does the composite score rank resumes closer to human judgement than TF-IDF alone, embedding alone, or skill overlap alone? (Q2) Which w_{1} works best? (Q3) How accurate are the parsed skills and experience? (Q4) Are scores stable across formats and unaffected by identity terms?"],
        ["Data", "A set of resumes and jobs (at least 30 resumes and 5 jobs, enough to compute rank correlations and bootstrap intervals), synthetic or consented, covering several skill domains; split into a validation part (to choose w_{1}) and a test part (to report)."],
        ["Ground truth", "At least two independent raters grade each resume–job pair on a 0–3 scale (0 = no fit, 3 = strong fit) using a written rubric. Agreement is reported with weighted Cohen’s kappa; disagreements are adjudicated by discussion."],
        ["Parsing metrics", "Skill extraction: precision, recall and F1 against hand-labelled skills; experience: mean absolute error in years; contact fields: exact-match rate."],
        ["Ranking metrics", "For each job, rank the resumes and compute nDCG@k {cite:ndcg}, precision@k (relevant = grade ≥ 2) and Spearman’s ρ with the human ranking."],
        ["Baselines and ablations", "B1: TF-IDF cosine only; B2: skill overlap only (w_{1} = 0); B3: embedding cosine only (w_{1} = 1); B4: composite for w_{1} = 0, 0.1, …, 1. Ablations: alias normalisation on/off; windowed embedding versus truncation to the model limit."],
        ["Procedure", "Choose w_{1} that maximises mean nDCG@5 on the validation part; report all methods on the test part with bootstrap confidence intervals over jobs; report sample sizes."],
        ["Robustness checks", "PDF versus DOCX versions of the same resume; shuffled section order; resumes that differ only in identity terms must receive the same score because identity is stripped (Sec. 3.5.12)."],
        ["Acceptance thresholds", "Fixed before the experiment is run, so that they cannot be tuned to the outcome; a method must at least match the best single-signal baseline (B1–B3) on the test part to be preferred."],
        ["Threats to validity", "Small samples; synthetic data may not represent real resumes; rater subjectivity; tuning on the validation part; model dependence. These will be stated with the results."],
        ["Timing measurements", "Performed on the reference machine after a warm-up, ten repetitions each; report median and 95th percentile and the full hardware / software description."],
    ], [3.4, 12.6], "evalproto", "Evaluation protocol for match quality", size=9.2, first_col_bold=True)

    d.h2("Test Execution, Debugging and Code Improvement")
    d.h3("Execution and results")
    d.p("The test cases of Sec. 5.4–5.6 are specified for automated execution with the Django test runner (unit, integration and API tests) and for manual or scripted execution (usability, compatibility and security checks). The specification fixes, for every case, the input and the result that must be observed. This report contains **no test execution results**: the cases have not been executed against a built application, so no pass rate, defect count, coverage figure, timing or accuracy figure is reported, and the performance targets of Sec. 2.6.5 and the evaluation of Sec. 5.7 remain targets and a method respectively.")
    d.p("When the cases are executed, the outcome of each is recorded with its test identifier, the date, the software and hardware environment, the observed result, a pass or fail verdict and, for a failure, the defect reference. A defect record states the severity (Sec. 5.3), the failing test, the root cause, the correction and the result of retesting.")
    d.h3("Debugging and code improvement")
    d.p("The procedure for a failed test is: reproduce with the smallest input; locate the fault with the Python debugger, logging and, for slow queries, `EXPLAIN ANALYZE` in PostgreSQL; correct it; add a regression test; and re-run the whole suite. Code improvement after the system tests comprises removal of duplicated code, profiling of the upload and ranking paths (for example with `cProfile`) before any optimisation, review of query counts per page, and refactoring of functions that exceed the size and nesting limits of Sec. 4.4.")
