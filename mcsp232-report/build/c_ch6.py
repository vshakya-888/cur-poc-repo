import os

SN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snippets")


def src(name):
    return open(os.path.join(SN, name)).read()


def run(d):
    d.chapter("System Security Measures")
    d.status("Complete (as design)", "Not implemented", "Security tests not executed")
    d.callout("pend", "STATUS.", "This chapter specifies the security measures **designed** for the system, including the creation of user profiles and access rights. None has yet been implemented or tested. The configuration excerpts are design-stage: the Nginx excerpt passed the web server’s configuration syntax test (`nginx -t`) and the Python excerpt was syntax-checked, but neither has been deployed.")
    d.p("Security is built in at several levels, as required by Section 11 of the synopsis and by the IGNOU assessment guidelines on confidentiality, integrity, authorisation and database-level security {cite:ignou}: the network and transport, the application, the database and the organisation of data and users. The controls are organised against the OWASP Top 10 risk categories {cite:owasp} and the OWASP Application Security Verification Standard {cite:asvs}.")

    d.h2("Assets, Actors and Threats")
    d.p("**Assets:** personal data in resumes and profiles; credentials and sessions; job and application data; match scores (which influence hiring); the skill master and configuration; the audit log. **Actors:** anonymous external attackers; authenticated but malicious users (a candidate trying to read another candidate’s data, a recruiter trying to see jobs of another organisation); and, less likely, an over-privileged administrator or an attacker who obtains an administrator account.")
    d.tbl(["OWASP category", "Threat in this system", "Control", "Test"], [
        ["A01 Broken access control", "A candidate reads another candidate’s resume by changing an id (IDOR); a recruiter ranks another recruiter’s job.", "Role check on every request; object-level permission classes (`IsJobOwner`, own-record queries); deny by default; resume files served only by an authorised view.", "TC-SEC-04, 05, 12; TC-INT-11"],
        ["A02 Cryptographic failures", "Passwords or personal data exposed in storage or transit.", "Salted password hashing; HTTPS with TLS 1.2+; HSTS; secure cookies; PostgreSQL connections on a private network (TLS recommended); disk encryption of the database and file volumes.", "TC-SEC-07, 08, 09"],
        ["A03 Injection", "SQL injection through search or forms; stored cross-site scripting through job titles and descriptions.", "Django ORM parameterised queries (no string-built SQL); `set_config` with bound parameters; template auto-escaping; input validation; Content-Security-Policy.", "TC-SEC-01, 02"],
        ["A04 Insecure design", "Compensatory score used as a sole decision; opaque ranking.", "Advisory use; two-component score and matched / missing skills shown; human decision; audit trail.", "Design review"],
        ["A05 Security misconfiguration", "Debug mode on; default credentials; exposed media directory.", "`DEBUG = False`; secrets from environment; `/media/` not exposed by Nginx; least-privilege database roles; settings reviewed with Django’s deployment check.", "Configuration checklist"],
        ["A06 Vulnerable components", "Known flaws in dependencies.", "Pinned versions; periodic update to the latest security releases (Django 5.2 receives security fixes until April 2028 {cite:djangodl}); a dependency audit before submission.", "Dependency audit"],
        ["A07 Identification and authentication failures", "Credential stuffing; weak passwords; session fixation or theft.", "Password validators; throttled login; session rotation on login; idle timeout; generic error messages; logout invalidates the session.", "TC-SEC-07, 08, 10"],
        ["A08 Software and data integrity failures", "Tampered audit log; malicious uploaded file executed.", "Audit table append-only for the application role; uploads validated, renamed, stored outside the web root, never executed; no unsafe deserialisation.", "TC-SEC-06, 11"],
        ["A09 Logging and monitoring failures", "Attacks go unnoticed.", "Audit log for authentication events, status changes, weight changes and administration; server log for errors; periodic review by the administrator.", "TC-INT-07"],
        ["A10 Server-side request forgery", "Not applicable: the application makes no outbound requests on user input.", "–", "–"],
    ], [3.0, 4.4, 6.6, 2.0], "threats", "Threats and controls mapped to OWASP Top 10 (2021)", size=8.6)

    d.h2("Authentication and Credential Management")
    d.bl([
        "**Password storage.** Django’s password hashers store a salted, iterated hash (PBKDF2 with SHA-256 by default) in `password_hash`; the plain password is never stored or logged.",
        "**Password policy.** Minimum length 8, not entirely numeric, not a common password, not similar to the user’s name or e-mail (FR-1.3).",
        "**Login.** E-mail and password; generic failure message; throttling (initially 5 attempts per minute per address); failed attempts recorded in the audit log.",
        "**Sessions.** Server-side sessions with a random identifier; the session is renewed on login; the cookie is `Secure`, `HttpOnly`, `SameSite=Lax`; idle timeout of 30 minutes; logout destroys the session.",
        "**Administrator accounts.** Created only by the first-run management command or by another administrator; strongly recommended to use a long passphrase; no self-registration as administrator.",
    ])

    d.h2("Authorisation: Role-Based Access Control")
    d.p("Access is granted by **role** (candidate, recruiter, admin) and then narrowed by **object ownership**. The decision is taken in the server before any data are read; hiding a link in the interface is never the only protection. {tab:rbac} is the access-control matrix used for the design and for the test TC-INT-11 (Y = allowed; “own” = only records belonging to the user; “own jobs” = only jobs posted by the recruiter; – = denied).")
    d.tbl(["Operation", "Public", "Candidate", "Recruiter", "Administrator"], [
        ["Register; log in", "Y", "Y", "Y", "Y"],
        ["Edit own profile", "–", "own", "own", "own (account)"],
        ["Upload, view, delete resume", "–", "own", "–", "–"],
        ["View parsed skills; correct skills", "–", "own", "–", "–"],
        ["Browse and search open jobs", "–", "Y", "own jobs", "–"],
        ["View recommendations", "–", "own", "–", "–"],
        ["Apply to a job; view own applications", "–", "own", "–", "–"],
        ["Create, edit, close jobs", "–", "–", "own jobs", "–"],
        ["View ranked applicants of a job", "–", "–", "own jobs", "–"],
        ["View an applicant’s profile and resume", "–", "–", "applicants to own jobs", "–"],
        ["Update application status", "–", "–", "own jobs", "–"],
        ["Run and export reports", "–", "–", "own jobs", "–"],
        ["Manage skill master", "–", "–", "–", "Y"],
        ["Manage users (activate, role)", "–", "–", "–", "Y"],
        ["Configure scoring weights", "–", "–", "–", "Y"],
        ["View audit log", "–", "–", "–", "Y"],
    ], [5.6, 1.6, 2.2, 3.4, 3.2], "rbac", "Access-control matrix", size=9, align=["left", "center", "center", "center", "center"])
    d.p("The administrator deliberately has no access to resumes and applicant data, following the principle of least privilege; support tasks that need such access would require an explicit, logged exception.")

    d.h2("Application-Level Security")
    d.tbl(["Control", "Design"], [
        ["CSRF", "Django’s CSRF middleware on all state-changing requests; the API uses session authentication and therefore requires the CSRF token."],
        ["XSS", "Template auto-escaping; user text never marked safe; JavaScript inserts text with `textContent`; CSP header `default-src 'self'` with Bootstrap and scripts served locally."],
        ["SQL injection", "All data access through the ORM; the few raw statements use bound parameters."],
        ["File upload", "Extension and signature checks; size limit at Nginx and in Django; generated file names; storage outside the web root with restrictive permissions; no execution; download through an authorised view with `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff`. Antivirus scanning is not included (limitation)."],
        ["Rate limiting", "DRF scoped throttles for login and upload."],
        ["Error handling", "Neutral error pages; no stack traces to users; detailed errors to the server log."],
        ["Secrets", "Read from environment variables; excluded from version control."],
        ["Clickjacking and MIME sniffing", "`X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`."],
    ], [3.4, 12.6], "appsec", "Application-level controls", size=9.3, first_col_bold=True)
    d.p("The security-related Django settings are collected in one excerpt (design-stage):")
    d.code(src("settings_security.py"), size=7.8)

    d.h2("Transport and Deployment Security")
    d.p("All traffic uses HTTPS. Nginx terminates TLS (versions 1.2 and 1.3), redirects HTTP to HTTPS, limits the request body, adds security headers and does not map the media directory; Gunicorn listens only on a local socket; the database port is open only to the application server. A certificate from a public certificate authority is required for a public deployment; a self-signed certificate suffices for a local demonstration.")
    d.code(src("nginx.conf"), size=7.8)

    d.h2("Database and Data Security")
    d.h3("Database privileges")
    d.p("The scripts of Sec. 4.2 implement three measures. (1) **Least privilege:** the application connects as a role that has only the privileges needed on application tables and cannot alter the schema. (2) **Append-only audit log:** the application role has INSERT and SELECT but no UPDATE, DELETE or TRUNCATE on `audit_log`. (3) **Views and a read-only reporting role:** report queries run through the views `v_job_shortlist`, `v_application_pipeline` and `v_skill_gap` under a role that can read only those views. Further hardening that is planned: `REVOKE CREATE ON SCHEMA public FROM PUBLIC`, TLS for database connections, and network restriction of port 5432 to the application host.")
    d.h3("Classification and protection of data")
    d.tbl(["Data item", "Sensitivity", "Where stored", "Protection", "Retention (to be decided)"], [
        ["Password hash", "High", "app_user", "Salted hash; never shown; never logged", "Until account deletion"],
        ["Resume file", "High (personal data)", "File store", "Outside web root; restrictive permissions; authorised download only", "Until deleted by the candidate or per policy [[PERIOD]]"],
        ["Parsed text (identity stripped) and embedding", "Medium", "resume", "Role-based access; deleted with the resume", "As above"],
        ["Contact details, profile", "High", "app_user, candidate_profile", "Own-record access; recruiters see only applicants to their jobs", "Until deletion"],
        ["Match scores", "Medium", "application, recommendation", "Visible to the owner and the job’s recruiter", "Per policy"],
        ["Audit log", "Medium", "audit_log", "Append-only; administrators only", "[[PERIOD]]"],
    ], [3.2, 2.4, 2.9, 4.8, 2.7], "dataclass", "Data classification and protection", size=8.6)
    d.p("**Backups** are made with `pg_dump` and a copy of the file directory, stored in a location with restricted access; restoring is to be rehearsed once before submission. **Data minimisation** is applied by storing only the identity-stripped text for scoring, and by not collecting demographic attributes.")

    d.h2("Privacy and Responsible Use")
    d.p("The processing of digital personal data in India is governed by the Digital Personal Data Protection Act, 2023 {cite:dpdp}. The design reflects its main ideas – notice and consent, purpose limitation, accuracy, storage limitation, reasonable security safeguards and the rights of the data principal to access, correct and erase – as follows. (This is a design intention, not legal advice; applicability and details should be confirmed.)")
    d.bl([
        "**Notice and consent.** The registration page states what is collected and why, and requires an explicit consent tick-box; the consent time is logged.",
        "**Purpose limitation.** Data are used only for screening, recommendation and application tracking.",
        "**Accuracy and correction.** Candidates can review and correct parsed data and skills.",
        "**Erasure.** A candidate can delete a resume (file, text, vector and links are removed; Sec. 3.4.4) and request deletion of the account.",
        "**Retention.** A retention period is to be decided and implemented as a scheduled purge ([[PERIOD]]).",
        "**Fair use.** Advisory scoring, identity-stripped text, transparent formula (Sec. 3.5.12).",
        "**Contact for grievances.** A contact address is to be shown on the site: [[CONTACT]].",
    ])

    d.h2("Creation of User Profiles and Access Rights")
    d.p("The procedure to create the user classes and rights at deployment is:")
    d.nl([
        "Create the database roles `irsjr_app` and `irsjr_report` and grant privileges with `roles.sql` (Sec. 4.2); store their passwords as environment variables.",
        "Run the migrations (owner role) and load the skill master and the initial `system_config` rows.",
        "Create the first administrator with a management command that prompts for a password; no default administrator password exists.",
        "Candidates and recruiters register themselves; the role is fixed at registration and can be changed only by an administrator, with an audit entry.",
        "Verify the access matrix of {tab:rbac} with the integration test TC-INT-11 before release.",
    ], fmt="{}.")

    d.h2("Verification and Status")
    d.p("The security tests TC-SEC-01 to TC-SEC-12 (Sec. 5.6) verify these measures; **none has been run**. Known limitations are listed in Sec. 8.1: no antivirus scanning of uploads, no multi-factor authentication, no e-mail verification of registrations, and no formal penetration test.")
