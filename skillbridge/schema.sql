-- SkillBridge 微课互学系统 · SQLite schema

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS courses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    code        TEXT NOT NULL UNIQUE,
    name        TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    course_id     INTEGER NOT NULL,
    name          TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    teach_tags    TEXT NOT NULL DEFAULT '',
    learn_tags    TEXT NOT NULL DEFAULT '',
    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (course_id, name),
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS sessions (
    token      TEXT PRIMARY KEY,
    user_id    INTEGER NOT NULL,
    csrf_token TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS lessons (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    author_id  INTEGER NOT NULL,
    title      TEXT NOT NULL,
    category   TEXT NOT NULL CHECK (category IN ('digital', 'craft')),
    tags       TEXT NOT NULL DEFAULT '',
    goal       TEXT NOT NULL,
    steps      TEXT NOT NULL,
    task       TEXT NOT NULL,
    evidence   TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'published' CHECK (status IN ('draft', 'published')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS learning_records (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    lesson_id     INTEGER NOT NULL,
    learner_id    INTEGER NOT NULL,
    status        TEXT NOT NULL DEFAULT 'started' CHECK (status IN ('started', 'submitted', 'completed')),
    evidence_text TEXT NOT NULL DEFAULT '',
    started_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    submitted_at  TEXT,
    completed_at  TEXT,
    UNIQUE (lesson_id, learner_id),
    FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE,
    FOREIGN KEY (learner_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS feedbacks (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    learning_id        INTEGER NOT NULL UNIQUE,
    teacher_id         INTEGER NOT NULL,
    clarity            INTEGER NOT NULL CHECK (clarity BETWEEN 1 AND 5),
    usability          INTEGER NOT NULL CHECK (usability BETWEEN 1 AND 5),
    would_learn_again  INTEGER NOT NULL CHECK (would_learn_again BETWEEN 1 AND 5),
    comment            TEXT NOT NULL DEFAULT '',
    created_at         TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (learning_id) REFERENCES learning_records(id) ON DELETE CASCADE,
    FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS badges (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL,
    badge      TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, badge),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_lessons_status ON lessons(status);
CREATE INDEX IF NOT EXISTS idx_lessons_author ON lessons(author_id);
CREATE INDEX IF NOT EXISTS idx_learning_learner ON learning_records(learner_id);
CREATE INDEX IF NOT EXISTS idx_learning_lesson ON learning_records(lesson_id);
CREATE INDEX IF NOT EXISTS idx_badges_user ON badges(user_id);
