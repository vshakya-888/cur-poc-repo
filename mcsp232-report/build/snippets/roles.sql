-- roles.sql : least-privilege database roles (Sec. 6.6).  Passwords are supplied at deployment.
CREATE ROLE irsjr_app    LOGIN PASSWORD 'set-at-deployment';
CREATE ROLE irsjr_report LOGIN PASSWORD 'set-at-deployment';

REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC;

GRANT SELECT, INSERT, UPDATE, DELETE ON
      app_user, candidate_profile, organization, recruiter, skill, job, job_skill,
      resume, resume_skill, application, recommendation, system_config
   TO irsjr_app;
GRANT SELECT, INSERT ON audit_log TO irsjr_app;          -- append-only for the application
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO irsjr_app;

GRANT SELECT ON v_job_shortlist, v_application_pipeline, v_skill_gap TO irsjr_report;
