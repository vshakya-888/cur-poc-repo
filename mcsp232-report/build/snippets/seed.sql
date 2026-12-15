-- seed.sql : load and clean the skill master from a CSV (skill_name,category,aliases separated by '|')
CREATE TEMP TABLE skill_stage (skill_name text, category text, aliases text);
\copy skill_stage FROM 'skills_seed.csv' WITH (FORMAT csv, HEADER true)

INSERT INTO skill (skill_name, category, aliases)
SELECT DISTINCT ON (lower(btrim(skill_name)))
       btrim(skill_name),
       NULLIF(btrim(category), ''),
       COALESCE(string_to_array(NULLIF(btrim(aliases), ''), '|'), '{}')
FROM   skill_stage
WHERE  btrim(skill_name) <> ''
ORDER  BY lower(btrim(skill_name))
ON CONFLICT DO NOTHING;                    -- also skips names that differ only in case
