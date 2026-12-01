-- Схема серверной БД (PostgreSQL). Соответствует docs/02_database_schema.md.

CREATE TABLE IF NOT EXISTS species (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    sort        INTEGER NOT NULL DEFAULT 0,
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS breeds (
    id                    TEXT PRIMARY KEY,
    species_id            TEXT NOT NULL REFERENCES species(id) ON DELETE CASCADE,
    name                  TEXT NOT NULL,
    subtitle              TEXT NOT NULL DEFAULT '',
    direction             TEXT NOT NULL CHECK (direction IN ('egg','meat','dual','ornamental')),
    egg_production_min    INTEGER,
    egg_production_max    INTEGER,
    egg_mass_min_g        REAL,
    egg_mass_max_g        REAL,
    female_weight_min_kg  REAL,
    female_weight_max_kg  REAL,
    male_weight_min_kg    REAL,
    male_weight_max_kg    REAL,
    hatchability_pct      INTEGER,
    survival_pct          INTEGER,
    origin                TEXT NOT NULL DEFAULT '',
    purpose               TEXT NOT NULL DEFAULT '',
    exterior              TEXT NOT NULL DEFAULT '',
    keeping               TEXT NOT NULL DEFAULT '',
    feeding               TEXT NOT NULL DEFAULT '',
    source                TEXT NOT NULL DEFAULT '',
    image_url             TEXT,
    feed_per_day_g        REAL,
    water_per_day_ml      REAL,
    tags                  JSONB NOT NULL DEFAULT '[]',
    version               INTEGER NOT NULL DEFAULT 1,
    updated_at            TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS breeds_species_idx ON breeds(species_id);
CREATE INDEX IF NOT EXISTS breeds_direction_idx ON breeds(direction);

CREATE TABLE IF NOT EXISTS breed_media (
    id          TEXT PRIMARY KEY,
    breed_id    TEXT NOT NULL REFERENCES breeds(id) ON DELETE CASCADE,
    kind        TEXT NOT NULL DEFAULT 'other',
    url         TEXT NOT NULL,
    sort        INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS feed_norms (
    id              TEXT PRIMARY KEY,
    breed_id        TEXT REFERENCES breeds(id) ON DELETE CASCADE,
    phase           TEXT NOT NULL CHECK (phase IN ('start','growth','layer','finish')),
    feed_per_day_g  REAL NOT NULL,
    water_per_day_ml REAL NOT NULL,
    source          TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS teachers (
    id            TEXT PRIMARY KEY,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name     TEXT NOT NULL DEFAULT '',
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tests (
    id          TEXT PRIMARY KEY,
    teacher_id  TEXT NOT NULL REFERENCES teachers(id) ON DELETE CASCADE,
    title       TEXT NOT NULL,
    topic       TEXT NOT NULL DEFAULT '',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS questions (
    id            TEXT PRIMARY KEY,
    test_id       TEXT NOT NULL REFERENCES tests(id) ON DELETE CASCADE,
    text          TEXT NOT NULL,
    image_url     TEXT,
    options       JSONB NOT NULL,
    correct_index INTEGER NOT NULL DEFAULT 0,
    sort          INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS access_codes (
    id          TEXT PRIMARY KEY,
    test_id     TEXT NOT NULL REFERENCES tests(id) ON DELETE CASCADE,
    code        TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS attempts (
    id            TEXT PRIMARY KEY,
    test_id       TEXT NOT NULL REFERENCES tests(id) ON DELETE CASCADE,
    student_code  TEXT NOT NULL,
    score         INTEGER NOT NULL DEFAULT 0,
    total         INTEGER NOT NULL DEFAULT 0,
    answers       JSONB NOT NULL DEFAULT '{}',
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS catalog_revisions (
    id          TEXT PRIMARY KEY,
    version     INTEGER NOT NULL,
    payload     JSONB NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
