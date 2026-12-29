-- SkillBridge 2.0 零风险操作模拟演练台 · SQLite schema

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
    bio           TEXT NOT NULL DEFAULT '',
    is_sample     INTEGER NOT NULL DEFAULT 0 CHECK (is_sample IN (0, 1)),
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

CREATE TABLE IF NOT EXISTS drills (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    author_id     INTEGER NOT NULL,
    title         TEXT NOT NULL,
    category      TEXT NOT NULL CHECK (category IN ('phone', 'office', 'appliance', 'campus')),
    audience      TEXT NOT NULL DEFAULT '通用',
    summary       TEXT NOT NULL,
    tags          TEXT NOT NULL DEFAULT '',
    bilibili_url  TEXT NOT NULL DEFAULT '',
    bilibili_bvid TEXT NOT NULL DEFAULT '',
    bilibili_p    INTEGER NOT NULL DEFAULT 1,
    bilibili_t    INTEGER NOT NULL DEFAULT 0,
    is_sample     INTEGER NOT NULL DEFAULT 0 CHECK (is_sample IN (0, 1)),
    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS drill_steps (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    drill_id    INTEGER NOT NULL,
    step_order  INTEGER NOT NULL,
    title       TEXT NOT NULL,
    instruction TEXT NOT NULL,
    image_path  TEXT NOT NULL,
    target_x    REAL NOT NULL CHECK (target_x >= 0.0 AND target_x <= 1.0),
    target_y    REAL NOT NULL CHECK (target_y >= 0.0 AND target_y <= 1.0),
    target_w    REAL NOT NULL CHECK (target_w > 0.0 AND target_w <= 1.0),
    target_h    REAL NOT NULL CHECK (target_h > 0.0 AND target_h <= 1.0),
    success_msg TEXT NOT NULL DEFAULT '点对了，进入下一步！',
    hint_text   TEXT NOT NULL DEFAULT '',
    traps_json  TEXT NOT NULL DEFAULT '[]',
    FOREIGN KEY (drill_id) REFERENCES drills(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS practice_runs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    drill_id        INTEGER NOT NULL,
    user_id         INTEGER,
    mode            TEXT NOT NULL DEFAULT 'guided' CHECK (mode IN ('guided', 'exam')),
    total_steps     INTEGER NOT NULL DEFAULT 1,
    completed_steps INTEGER NOT NULL DEFAULT 0,
    trap_hits       INTEGER NOT NULL DEFAULT 0,
    miss_clicks     INTEGER NOT NULL DEFAULT 0,
    hint_uses       INTEGER NOT NULL DEFAULT 0,
    passed          INTEGER NOT NULL DEFAULT 0 CHECK (passed IN (0, 1)),
    duration_sec    INTEGER NOT NULL DEFAULT 0,
    started_at      TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at    TEXT,
    FOREIGN KEY (drill_id) REFERENCES drills(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS click_events (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id     INTEGER NOT NULL,
    drill_id   INTEGER NOT NULL,
    step_id    INTEGER NOT NULL,
    x          REAL NOT NULL CHECK (x >= 0.0 AND x <= 1.0),
    y          REAL NOT NULL CHECK (y >= 0.0 AND y <= 1.0),
    outcome    TEXT NOT NULL CHECK (outcome IN ('hit', 'trap', 'miss')),
    trap_label TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (run_id) REFERENCES practice_runs(id) ON DELETE CASCADE,
    FOREIGN KEY (drill_id) REFERENCES drills(id) ON DELETE CASCADE,
    FOREIGN KEY (step_id) REFERENCES drill_steps(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS step_tips (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    drill_id      INTEGER NOT NULL,
    step_id       INTEGER NOT NULL,
    author_id     INTEGER NOT NULL,
    device_tag    TEXT NOT NULL DEFAULT '通用',
    content       TEXT NOT NULL,
    helpful_count INTEGER NOT NULL DEFAULT 0,
    is_sample     INTEGER NOT NULL DEFAULT 0 CHECK (is_sample IN (0, 1)),
    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (drill_id) REFERENCES drills(id) ON DELETE CASCADE,
    FOREIGN KEY (step_id) REFERENCES drill_steps(id) ON DELETE CASCADE,
    FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tip_votes (
    tip_id     INTEGER NOT NULL,
    user_id    INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (tip_id, user_id),
    FOREIGN KEY (tip_id) REFERENCES step_tips(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_drills_category ON drills(category);
CREATE INDEX IF NOT EXISTS idx_drills_author ON drills(author_id);
CREATE INDEX IF NOT EXISTS idx_steps_drill ON drill_steps(drill_id, step_order);
CREATE INDEX IF NOT EXISTS idx_runs_drill ON practice_runs(drill_id);
CREATE INDEX IF NOT EXISTS idx_clicks_step ON click_events(step_id);
CREATE INDEX IF NOT EXISTS idx_clicks_drill ON click_events(drill_id);
CREATE INDEX IF NOT EXISTS idx_tips_step ON step_tips(step_id);
