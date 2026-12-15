-- schema.sql : physical schema of the Intelligent Resume Screening and Job Recommendation System
-- Target: PostgreSQL 16 with the pgvector extension.  Design-stage script.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE app_user (
    user_id        SERIAL       PRIMARY KEY,
    full_name      VARCHAR(100) NOT NULL,
    email          VARCHAR(120) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    role           VARCHAR(15)  NOT NULL CHECK (role IN ('candidate', 'recruiter', 'admin')),
    is_active      BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at     TIMESTAMPTZ  NOT NULL DEFAULT now(),
    CONSTRAINT ck_email_lower CHECK (email = lower(email))
);

CREATE TABLE candidate_profile (
    candidate_id      SERIAL PRIMARY KEY,
    user_id           INT NOT NULL UNIQUE REFERENCES app_user (user_id) ON DELETE CASCADE,
    phone             VARCHAR(15),
    location          VARCHAR(100),
    headline          VARCHAR(150),
    total_experience  NUMERIC(4,1) CHECK (total_experience >= 0),
    education_level   VARCHAR(50)
);

CREATE TABLE organization (
    org_id    SERIAL PRIMARY KEY,
    org_name  VARCHAR(120) NOT NULL,
    industry  VARCHAR(80),
    location  VARCHAR(100)
);

CREATE TABLE recruiter (
    recruiter_id  SERIAL PRIMARY KEY,
    user_id       INT NOT NULL UNIQUE REFERENCES app_user (user_id) ON DELETE CASCADE,
    org_id        INT NOT NULL REFERENCES organization (org_id) ON DELETE RESTRICT,
    designation   VARCHAR(80)
);

CREATE TABLE skill (
    skill_id    SERIAL PRIMARY KEY,
    skill_name  VARCHAR(80) NOT NULL UNIQUE,
    category    VARCHAR(50),
    aliases     TEXT[] NOT NULL DEFAULT '{}'
);

CREATE TABLE job (
    job_id           SERIAL PRIMARY KEY,
    recruiter_id     INT NOT NULL REFERENCES recruiter (recruiter_id) ON DELETE RESTRICT,
    title            VARCHAR(120) NOT NULL,
    description      TEXT NOT NULL,
    min_experience   NUMERIC(4,1) CHECK (min_experience >= 0),
    location         VARCHAR(100),
    employment_type  VARCHAR(30) CHECK (employment_type IN ('full-time', 'part-time', 'intern')),
    status           VARCHAR(15) NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'closed')),
    posted_date      TIMESTAMPTZ NOT NULL DEFAULT now(),
    embedding        VECTOR(384)
);

CREATE TABLE job_skill (
    job_id    INT NOT NULL REFERENCES job (job_id) ON DELETE CASCADE,
    skill_id  INT NOT NULL REFERENCES skill (skill_id) ON DELETE RESTRICT,
    weight    NUMERIC(3,2) NOT NULL CHECK (weight > 0 AND weight <= 1),
    PRIMARY KEY (job_id, skill_id)
);

CREATE TABLE resume (
    resume_id         SERIAL PRIMARY KEY,
    candidate_id      INT NOT NULL REFERENCES candidate_profile (candidate_id) ON DELETE CASCADE,
    file_path         VARCHAR(255) NOT NULL,
    parsed_text       TEXT,
    embedding         VECTOR(384),
    total_experience  NUMERIC(4,1) CHECK (total_experience >= 0),
    uploaded_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_resume_owner UNIQUE (resume_id, candidate_id)
);

CREATE TABLE resume_skill (
    resume_id    INT NOT NULL REFERENCES resume (resume_id) ON DELETE CASCADE,
    skill_id     INT NOT NULL REFERENCES skill (skill_id) ON DELETE RESTRICT,
    proficiency  VARCHAR(20) CHECK (proficiency IN ('beginner', 'intermediate', 'expert')),
    PRIMARY KEY (resume_id, skill_id)
);

CREATE TABLE application (
    application_id  SERIAL PRIMARY KEY,
    job_id          INT NOT NULL REFERENCES job (job_id) ON DELETE CASCADE,
    candidate_id    INT NOT NULL REFERENCES candidate_profile (candidate_id) ON DELETE CASCADE,
    resume_id       INT,
    match_score     NUMERIC(5,2) CHECK (match_score BETWEEN 0 AND 100),
    semantic_score  NUMERIC(5,4) CHECK (semantic_score BETWEEN 0 AND 1),
    skill_score     NUMERIC(5,4) CHECK (skill_score BETWEEN 0 AND 1),
    status          VARCHAR(20) NOT NULL DEFAULT 'applied'
                    CHECK (status IN ('applied', 'shortlisted', 'interview', 'rejected')),
    applied_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_application UNIQUE (job_id, candidate_id),
    -- the resume must belong to the applicant; deleting a resume only clears resume_id
    CONSTRAINT fk_application_resume_owner FOREIGN KEY (resume_id, candidate_id)
        REFERENCES resume (resume_id, candidate_id) ON DELETE SET NULL (resume_id)
);

CREATE TABLE recommendation (
    recommendation_id  SERIAL PRIMARY KEY,
    candidate_id       INT NOT NULL REFERENCES candidate_profile (candidate_id) ON DELETE CASCADE,
    job_id             INT NOT NULL REFERENCES job (job_id) ON DELETE CASCADE,
    score              NUMERIC(5,2) NOT NULL CHECK (score BETWEEN 0 AND 100),
    generated_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_recommendation UNIQUE (candidate_id, job_id)
);

CREATE TABLE audit_log (
    log_id       BIGSERIAL PRIMARY KEY,
    user_id      INT REFERENCES app_user (user_id) ON DELETE SET NULL,
    action       VARCHAR(50) NOT NULL,
    entity_type  VARCHAR(50),
    entity_id    INT,
    details      JSONB,
    ip_address   INET,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE system_config (
    config_key    VARCHAR(50) PRIMARY KEY,
    config_value  VARCHAR(255) NOT NULL,
    updated_by    INT REFERENCES app_user (user_id) ON DELETE SET NULL,
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- indexes (Sec. 3.4.6)
CREATE UNIQUE INDEX ux_skill_name_ci ON skill (lower(skill_name));   -- skill names unique ignoring case
CREATE INDEX ix_job_status          ON job (status);
CREATE INDEX ix_job_recruiter       ON job (recruiter_id);
CREATE INDEX ix_application_ranking ON application (job_id, match_score DESC);
CREATE INDEX ix_application_cand    ON application (candidate_id);
CREATE INDEX ix_recommendation_cand ON recommendation (candidate_id, score DESC);
CREATE INDEX ix_job_skill_skill     ON job_skill (skill_id);
CREATE INDEX ix_resume_skill_skill  ON resume_skill (skill_id);
CREATE INDEX ix_resume_candidate    ON resume (candidate_id);
CREATE INDEX ix_audit_created       ON audit_log (created_at);
CREATE INDEX ix_audit_user          ON audit_log (user_id);
CREATE INDEX ix_job_embedding_hnsw  ON job USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64) WHERE status = 'open';

-- initial configuration (w2 is always 1 - w1; w1 = 0.50 is an assumed, uncalibrated starting value)
INSERT INTO system_config (config_key, config_value) VALUES
    ('w1', '0.50'),
    ('embedding_model', 'sentence-transformers/all-MiniLM-L6-v2'),
    ('similarity_backend', 'embedding'),
    ('max_upload_mb', '5'),
    ('recommend_top_n', '20');
