-- Knowledge Factory — reference schema.
-- The application also creates these tables automatically via SQLAlchemy on startup.
-- This file is provided for DBAs / migrations / inspection.

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TYPE user_role     AS ENUM ('ADMIN', 'TECHNICAL_LEAD', 'INTERN');
CREATE TYPE user_status   AS ENUM ('INACTIVE', 'PENDING_PASSWORD', 'ACTIVE', 'DEACTIVATED');
CREATE TYPE attend_status AS ENUM ('PRESENT', 'LEAVE');

CREATE TABLE batches (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name            VARCHAR(120) NOT NULL,
    district        VARCHAR(120) NOT NULL,
    tech_stack      VARCHAR(80)  NOT NULL,
    start_date      DATE         NOT NULL,
    duration_weeks  INTEGER      NOT NULL DEFAULT 8,
    tl_id           UUID UNIQUE,                    -- one TL per batch
    created_at      TIMESTAMP DEFAULT NOW()
);
CREATE INDEX idx_batches_district  ON batches(district);
CREATE INDEX idx_batches_techstack ON batches(tech_stack);

CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name            VARCHAR(120) NOT NULL,
    email           VARCHAR(255) UNIQUE NOT NULL,
    password_hash   VARCHAR(255),                   -- nullable until set
    role            user_role    NOT NULL,
    status          user_status  NOT NULL DEFAULT 'INACTIVE',
    tech_stack      VARCHAR(80),
    batch_id        UUID REFERENCES batches(id),
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW(),
    last_login_at   TIMESTAMP
);
ALTER TABLE batches ADD CONSTRAINT batches_tl_fk FOREIGN KEY (tl_id) REFERENCES users(id);

CREATE TABLE weekly_plans (
    id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    week_number  INTEGER NOT NULL CHECK (week_number BETWEEN 1 AND 8),
    tech_stack   VARCHAR(80) NOT NULL,
    title        VARCHAR(255) NOT NULL,
    description  TEXT,
    created_by   UUID NOT NULL REFERENCES users(id),
    created_at   TIMESTAMP DEFAULT NOW(),
    UNIQUE (week_number, tech_stack)
);

CREATE TABLE tasks (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    plan_id     UUID NOT NULL REFERENCES weekly_plans(id) ON DELETE CASCADE,
    title       VARCHAR(255) NOT NULL,
    description TEXT,
    day_index   INTEGER
);

CREATE TABLE submissions (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    intern_id     UUID NOT NULL REFERENCES users(id),
    task_id       UUID REFERENCES tasks(id),
    week_number   INTEGER NOT NULL,
    submitted_for DATE NOT NULL,
    content       TEXT NOT NULL,
    blockers      TEXT,
    created_at    TIMESTAMP DEFAULT NOW()
);
CREATE INDEX ix_submission_intern_date ON submissions(intern_id, submitted_for);

CREATE TABLE attendance (
    id        UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id   UUID NOT NULL REFERENCES users(id),
    day       DATE NOT NULL,
    status    attend_status NOT NULL DEFAULT 'PRESENT',
    marked_at TIMESTAMP DEFAULT NOW(),
    UNIQUE (user_id, day)
);

CREATE TABLE evaluations (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    intern_id           UUID NOT NULL REFERENCES users(id),
    tl_id               UUID NOT NULL REFERENCES users(id),
    week_number         INTEGER NOT NULL,
    tl_score            DOUBLE PRECISION NOT NULL CHECK (tl_score BETWEEN 0 AND 4),
    daily_update_score  DOUBLE PRECISION NOT NULL DEFAULT 0,
    attendance_score    DOUBLE PRECISION NOT NULL DEFAULT 0,
    weekly_score        DOUBLE PRECISION NOT NULL DEFAULT 0,
    feedback            TEXT,
    created_at          TIMESTAMP DEFAULT NOW(),
    UNIQUE (intern_id, week_number)
);

CREATE TABLE auth_tokens (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES users(id),
    token       VARCHAR(255) UNIQUE NOT NULL,
    purpose     VARCHAR(30) NOT NULL,                 -- ACTIVATION | RESET
    expires_at  TIMESTAMP NOT NULL,
    used        BOOLEAN NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE notifications (
    id         UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id    UUID NOT NULL REFERENCES users(id),
    title      VARCHAR(255) NOT NULL,
    message    TEXT NOT NULL,
    kind       VARCHAR(40) DEFAULT 'INFO',
    read       BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);
