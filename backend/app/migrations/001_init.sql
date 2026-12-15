CREATE TABLE IF NOT EXISTS progress (
    challenge_id TEXT PRIMARY KEY,
    status TEXT NOT NULL DEFAULT 'not_started'
        CHECK (status IN ('not_started', 'in_progress', 'solved', 'walkthrough_open')),
    started_at TEXT,
    last_active_at TEXT,
    solved_at TEXT,
    surrendered_at TEXT,
    walkthrough_unlocked_at TEXT,
    timer_accumulated_sec INTEGER NOT NULL DEFAULT 0,
    timer_started_at TEXT,
    hints_unlocked INTEGER NOT NULL DEFAULT 0,
    hints_cost INTEGER NOT NULL DEFAULT 0,
    score INTEGER NOT NULL DEFAULT 0,
    wrong_attempts INTEGER NOT NULL DEFAULT 0,
    total_attempts INTEGER NOT NULL DEFAULT 0,
    reflection_completed_at TEXT,
    needs_review INTEGER NOT NULL DEFAULT 0,
    reviewed_at TEXT
);

CREATE TABLE IF NOT EXISTS attempt_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    challenge_id TEXT NOT NULL,
    submitted_at TEXT NOT NULL,
    correct INTEGER NOT NULL CHECK (correct IN (0, 1))
);

CREATE INDEX IF NOT EXISTS idx_attempt_log_challenge
    ON attempt_log (challenge_id, submitted_at);

CREATE TABLE IF NOT EXISTS hint_unlocks (
    challenge_id TEXT NOT NULL,
    level INTEGER NOT NULL,
    unlocked_at TEXT NOT NULL,
    PRIMARY KEY (challenge_id, level)
);

CREATE TABLE IF NOT EXISTS notes (
    challenge_id TEXT PRIMARY KEY,
    content TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reflections (
    challenge_id TEXT PRIMARY KEY,
    answers_json TEXT NOT NULL DEFAULT '[]',
    completed_at TEXT,
    needs_review INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS lab_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    challenge_id TEXT NOT NULL,
    action TEXT NOT NULL,
    at TEXT NOT NULL,
    detail TEXT
);

CREATE TABLE IF NOT EXISTS app_state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
