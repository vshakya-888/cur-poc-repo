DG = "/agent/repos/cur-poc-repo/mcsp232-report/diagrams/"
P = "‹…›"


def run(d):
    d.chapter("Reports, Dashboard and Screen Layouts")
    d.status("Layouts complete", "Reports not implemented", "No real output exists")
    d.callout("test", "LAYOUTS ONLY.", "This chapter contains **sample layouts**, as the IGNOU guidelines request, not output of the system. All values appear as placeholders in angle quotes (for example ‹score›). They must not be read as examples of real results. Screen dumps of the implemented system are pending (Sec. 7.5).")

    d.h2("Catalogue of Reports")
    d.p("The five reports listed in Section 9.9 of the synopsis, and the dashboard of Module 7, are catalogued in {tab:repcat}. All reports are generated from the database views of Sec. 4.2 (or, for the recommendation list and audit log, directly from the corresponding tables) and are available on screen; the recruiter reports can be exported as CSV and PDF.")
    d.tbl(["ID", "Report", "Purpose", "Audience", "Source", "Parameters", "Formats"], [
        ["R1", "Ranked candidate shortlist for each job", "Compare applicants of a job by match score and see why", "Recruiter", "v_job_shortlist", "job; status filter", "Screen, PDF, CSV"],
        ["R2", "Personalised job-recommendation list", "Show a candidate the best-matching open jobs", "Candidate", "recommendation, job", "candidate (implicit)", "Screen, PDF"],
        ["R3", "Application status / pipeline report", "Count and list applications by status", "Recruiter", "v_application_pipeline", "job; date range", "Screen, PDF, CSV"],
        ["R4", "Skill-gap analysis", "Required skills most often missing among applicants", "Recruiter", "v_skill_gap", "job", "Screen, PDF, CSV"],
        ["R5", "Administrative audit and activity log", "Trace actions and changes", "Administrator", "audit_log", "user; action; date range", "Screen, CSV"],
        ["D1", "Recruiter dashboard", "At-a-glance counts and charts", "Recruiter", "views above", "none", "Screen"],
    ], [0.9, 3.2, 3.6, 1.8, 2.5, 2.2, 1.8], "repcat", "Report catalogue", size=8.5)

    d.h2("Sample Report Layouts")
    d.h3("R1 – Ranked candidate shortlist")
    d.p("Header: **Job** ‹title› (id ‹job_id›) · **Organisation** ‹name› · **Generated** ‹date, time› · **Weights in use** w_{1} = ‹0.xx›, w_{2} = ‹0.xx› · **Applicants** ‹n›.", size=10.5)
    d.tbl(["Rank", "Candidate", "Match score", "Semantic (0–1)", "Skill overlap (0–1)", "Exp. (y)", "Meets min. exp.", "Matched skills", "Missing skills", "Status"], [
        ["1", "‹name›", "‹00.00›", "‹0.0000›", "‹0.0000›", "‹x.x›", "‹Y/N›", "‹list›", "‹list›", "‹status›"],
        ["2", "‹name›", "‹00.00›", "‹0.0000›", "‹0.0000›", "‹x.x›", "‹Y/N›", "‹list›", "‹list›", "‹status›"],
        ["…", "…", "…", "…", "…", "…", "…", "…", "…", "…"],
    ], [1.0, 1.9, 1.5, 1.5, 1.6, 1.1, 1.4, 2.0, 2.0, 1.6], "rep_short", "Sample layout of report R1 (placeholders only)", size=7.8, align=["center"] + ["left"] * 9)
    d.h3("R2 – Personalised job-recommendation list")
    d.p("Header: **Candidate** ‹name› · **Resume used** ‹file name, upload date› · **Generated** ‹date, time›.", size=10.5)
    d.tbl(["#", "Job title", "Organisation", "Location", "Type", "Match score", "Matched skills", "Missing skills"], [
        ["1", "‹title›", "‹organisation›", "‹city›", "‹type›", "‹00.00›", "‹list›", "‹list›"],
        ["2", "‹title›", "‹organisation›", "‹city›", "‹type›", "‹00.00›", "‹list›", "‹list›"],
        ["…", "…", "…", "…", "…", "…", "…", "…"],
    ], [0.8, 2.6, 2.4, 1.8, 1.4, 1.7, 2.6, 2.7], "rep_reco", "Sample layout of report R2 (placeholders only)", size=8.2)
    d.h3("R3 – Application status / pipeline report")
    d.tbl(["Job", "Applied", "Shortlisted", "Interview", "Rejected", "Total"], [
        ["‹title› (‹job_id›)", "‹n›", "‹n›", "‹n›", "‹n›", "‹n›"],
        ["‹title› (‹job_id›)", "‹n›", "‹n›", "‹n›", "‹n›", "‹n›"],
        ["**All jobs**", "‹Σ›", "‹Σ›", "‹Σ›", "‹Σ›", "‹Σ›"],
    ], [5.0, 2.2, 2.4, 2.2, 2.2, 2.0], "rep_pipe", "Sample layout of report R3 (placeholders only)", size=9, align=["left"] + ["center"] * 5)
    d.h3("R4 – Skill-gap analysis")
    d.tbl(["Job", "Required skill", "Weight", "Applicants", "Lacking the skill", "% lacking"], [
        ["‹title›", "‹skill›", "‹0.xx›", "‹n›", "‹n›", "‹xx.x %›"],
        ["‹title›", "‹skill›", "‹0.xx›", "‹n›", "‹n›", "‹xx.x %›"],
        ["…", "…", "…", "…", "…", "…"],
    ], [3.6, 3.4, 1.6, 2.2, 2.8, 2.4], "rep_gap", "Sample layout of report R4 (placeholders only)", size=9, align=["left", "left", "center", "center", "center", "center"])
    d.h3("R5 – Administrative audit and activity log")
    d.tbl(["Time", "User", "Action", "Entity", "Details"], [
        ["‹yyyy-mm-dd hh:mm›", "‹e-mail / id›", "‹login_failed / status_change / weights_changed ...›", "‹type, id›", "‹old → new›"],
        ["‹yyyy-mm-dd hh:mm›", "‹e-mail / id›", "‹action›", "‹type, id›", "‹details›"],
    ], [3.0, 2.8, 4.4, 2.2, 3.6], "rep_audit", "Sample layout of report R5 (placeholders only)", size=9)

    d.h2("Dashboard Layout")
    d.p("The recruiter dashboard ({fig:wf_dash}) shows four counters (open jobs, applications, shortlisted, interviews), a bar chart of applications per job, a bar chart of the most frequently missing skills for a selected job, and buttons to export reports. The indicators are defined as follows.")
    d.tbl(["Indicator", "Definition"], [
        ["Open jobs", "Number of the recruiter’s jobs with status open."],
        ["Applications", "Number of applications to the recruiter’s jobs (optionally within a date range)."],
        ["Shortlisted / Interviews", "Number of applications currently in the status shortlisted / interview."],
        ["Applications per job", "Count of applications grouped by job."],
        ["Top skill gaps", "For a selected job, the required skills ordered by the share of applicants who lack them (from v_skill_gap)."],
    ], [4.0, 12.0], "kpis", "Dashboard indicators", size=9.5, first_col_bold=True)
    d.fig(DG + "wf_dashboard.png", "wf_dash", "Wireframe W9 – recruiter reports and dashboard", 14.5)

    d.h2("Screen Layouts")
    d.p("The layouts of the principal screens are the wireframes W1–W8 in Sec. 3.8 ({fig:wf_login} to {fig:wf_admin}) and W9 above. They define the fields, controls and validation of each screen and will be compared with the implemented screens.")

    d.h2("Screen Dumps (pending)")
    d.callout("ph", "SCREEN DUMPS REQUIRED.", "IGNOU requires screen dumps for the various screens/user interfaces, placed in proper order in the report. No screen exists yet. After implementation, capture each screen listed below (full browser window with the address bar, with sample data that is synthetic or used with consent), insert the image in the “Screen dump” column or on a following page, and change the status to {{ok:Inserted}}.")
    d.tbl(["Screen", "Name", "Wireframe", "Screen dump", "Status"], [
        ["S02 / S03", "Register / Login", "W1", "[[insert]]", "{{test:Pending}}"],
        ["S04", "Candidate dashboard", "W2", "[[insert]]", "{{test:Pending}}"],
        ["S06", "Resume upload and parsed-resume review", "W3", "[[insert]]", "{{test:Pending}}"],
        ["S07 – S09", "Job search, job detail, recommendations", "W4", "[[insert]]", "{{test:Pending}}"],
        ["S10 / S11", "Apply confirmation, my applications", "W7", "[[insert]]", "{{test:Pending}}"],
        ["S12", "Recruiter dashboard", "W9", "[[insert]]", "{{test:Pending}}"],
        ["S13 / S14", "Post / edit job, my jobs", "W5", "[[insert]]", "{{test:Pending}}"],
        ["S15 / S16", "Ranked applicants; candidate detail", "W6", "[[insert]]", "{{test:Pending}}"],
        ["S17", "Reports (R1, R3, R4) and exports", "W9", "[[insert]]", "{{test:Pending}}"],
        ["S18 – S21", "Skill master, users, scoring weights, audit log", "W8", "[[insert]]", "{{test:Pending}}"],
        ["–", "Sample output files (CSV, PDF) of R1–R5", "{tab:rep_short} – {tab:rep_audit}", "[[insert]]", "{{test:Pending}}"],
    ], [1.9, 5.7, 2.0, 3.6, 2.8], "dumps", "Register of screen dumps to be inserted", size=9)
