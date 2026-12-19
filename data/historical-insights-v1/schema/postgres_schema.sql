-- Hustlyspace Historical Insights MVP schema (PostgreSQL / Supabase-friendly)
-- This is a schema only. Seed rows are supplied in JSON/CSV and should be loaded after review.

CREATE TABLE IF NOT EXISTS data_sources (
  source_id TEXT PRIMARY KEY,
  competition_slug TEXT,
  publisher TEXT NOT NULL,
  title TEXT NOT NULL,
  source_url TEXT NOT NULL,
  published_at DATE,
  source_type TEXT,
  authority TEXT,
  claims JSONB NOT NULL DEFAULT '[]'::jsonb,
  notes TEXT,
  captured_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (source_url)
);

CREATE TABLE IF NOT EXISTS competitions (
  competition_id TEXT PRIMARY KEY,
  slug TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  aliases JSONB NOT NULL DEFAULT '[]'::jsonb,
  organizer TEXT,
  official_url TEXT,
  geography_scope TEXT,
  domains JSONB NOT NULL DEFAULT '[]'::jsonb,
  difficulty_level SMALLINT CHECK (difficulty_level BETWEEN 1 AND 5),
  difficulty_label TEXT,
  difficulty_is_official BOOLEAN NOT NULL DEFAULT FALSE,
  difficulty_rationale TEXT,
  eligibility_summary TEXT,
  team_size_min SMALLINT,
  team_size_max SMALLINT,
  skill_tags JSONB NOT NULL DEFAULT '[]'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS competition_editions (
  edition_id TEXT PRIMARY KEY,
  competition_id TEXT NOT NULL REFERENCES competitions(competition_id) ON DELETE CASCADE,
  season_label TEXT NOT NULL,
  status TEXT NOT NULL,
  geography_scope TEXT NOT NULL,
  start_date DATE,
  end_date DATE,
  data_quality_flags JSONB NOT NULL DEFAULT '[]'::jsonb,
  edition_notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (competition_id, season_label)
);

CREATE TABLE IF NOT EXISTS competition_metrics (
  metric_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  edition_id TEXT NOT NULL REFERENCES competition_editions(edition_id) ON DELETE CASCADE,
  metric_key TEXT NOT NULL,
  metric_value NUMERIC,
  operator TEXT NOT NULL DEFAULT '=',
  unit TEXT NOT NULL,
  stage TEXT,
  population_definition TEXT NOT NULL,
  geography_scope TEXT,
  quality_label TEXT NOT NULL,
  is_derived BOOLEAN NOT NULL DEFAULT FALSE,
  formula TEXT,
  source_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
  notes TEXT,
  CHECK (operator IN ('=', '>', '>=', '<', '<='))
);

CREATE TABLE IF NOT EXISTS competition_rounds (
  round_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  edition_id TEXT NOT NULL REFERENCES competition_editions(edition_id) ON DELETE CASCADE,
  round_order SMALLINT NOT NULL,
  round_name TEXT NOT NULL,
  format TEXT,
  deliverables JSONB NOT NULL DEFAULT '[]'::jsonb,
  source_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
  UNIQUE (edition_id, round_order)
);

CREATE TABLE IF NOT EXISTS rubric_criteria (
  rubric_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  edition_id TEXT NOT NULL REFERENCES competition_editions(edition_id) ON DELETE CASCADE,
  stage TEXT NOT NULL,
  criterion_name TEXT NOT NULL,
  criterion_description TEXT,
  max_points NUMERIC,
  weight_pct NUMERIC,
  official_numeric BOOLEAN NOT NULL DEFAULT FALSE,
  source_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
  notes TEXT
);

CREATE TABLE IF NOT EXISTS competition_outcomes (
  outcome_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  edition_id TEXT NOT NULL REFERENCES competition_editions(edition_id) ON DELETE CASCADE,
  rank SMALLINT,
  team_name TEXT,
  institution_name TEXT,
  award TEXT,
  advancement_stage TEXT,
  source_ids JSONB NOT NULL DEFAULT '[]'::jsonb
);

CREATE TABLE IF NOT EXISTS edition_source_links (
  edition_id TEXT NOT NULL REFERENCES competition_editions(edition_id) ON DELETE CASCADE,
  source_id TEXT NOT NULL REFERENCES data_sources(source_id) ON DELETE CASCADE,
  PRIMARY KEY (edition_id, source_id)
);

CREATE INDEX IF NOT EXISTS idx_editions_competition ON competition_editions(competition_id);
CREATE INDEX IF NOT EXISTS idx_metrics_edition_key ON competition_metrics(edition_id, metric_key);
CREATE INDEX IF NOT EXISTS idx_rounds_edition ON competition_rounds(edition_id, round_order);
CREATE INDEX IF NOT EXISTS idx_rubric_edition_stage ON rubric_criteria(edition_id, stage);

-- Historical insight should query only compatible metric units and scopes.
-- Never derive conversion rates from mixed units (e.g. registered projects vs finalist teams).
