-- views.sql : read-only views used by Module 7 (reports) and the reporting role
CREATE VIEW v_job_shortlist AS
SELECT a.job_id, a.application_id, a.candidate_id, u.full_name AS candidate_name,
       a.match_score, a.semantic_score, a.skill_score,
       r.total_experience, j.min_experience,
       (r.total_experience >= j.min_experience) AS meets_min_experience,
       a.status, a.applied_at,
       ROW_NUMBER() OVER (PARTITION BY a.job_id
                          ORDER BY a.match_score DESC, a.skill_score DESC,
                                   a.applied_at, a.resume_id) AS rank_no
FROM   application a
JOIN   job j               ON j.job_id = a.job_id
JOIN   candidate_profile c ON c.candidate_id = a.candidate_id
JOIN   app_user u          ON u.user_id = c.user_id
LEFT   JOIN resume r       ON r.resume_id = a.resume_id;

CREATE VIEW v_application_pipeline AS
SELECT j.recruiter_id, a.job_id, a.status, COUNT(*) AS applications
FROM   application a
JOIN   job j ON j.job_id = a.job_id
GROUP  BY j.recruiter_id, a.job_id, a.status;

CREATE VIEW v_skill_gap AS
SELECT js.job_id, s.skill_id, s.skill_name, js.weight,
       COUNT(*)                                   AS applicants_total,
       COUNT(*) FILTER (WHERE rs.skill_id IS NULL) AS applicants_missing
FROM   job_skill js
JOIN   skill s        ON s.skill_id = js.skill_id
JOIN   application a  ON a.job_id = js.job_id
LEFT   JOIN resume_skill rs ON rs.resume_id = a.resume_id AND rs.skill_id = js.skill_id
GROUP  BY js.job_id, s.skill_id, s.skill_name, js.weight;
