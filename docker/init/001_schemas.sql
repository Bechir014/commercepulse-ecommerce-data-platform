CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS intermediate;
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS monitoring;

CREATE TABLE IF NOT EXISTS raw.ingestion_logs (
    execution_id UUID NOT NULL,
    source_file TEXT NOT NULL,
    rows_read BIGINT NOT NULL DEFAULT 0,
    rows_inserted BIGINT NOT NULL DEFAULT 0,
    rows_rejected BIGINT NOT NULL DEFAULT 0,
    execution_status VARCHAR(20) NOT NULL,
    started_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ,
    error_message TEXT,
    PRIMARY KEY (execution_id, source_file),
    CONSTRAINT ingestion_status_valid CHECK (execution_status IN ('running','success','failed'))
);
CREATE INDEX IF NOT EXISTS idx_ingestion_logs_completed_at
ON raw.ingestion_logs (completed_at DESC);

CREATE TABLE IF NOT EXISTS monitoring.pipeline_runs (
    execution_id UUID PRIMARY KEY,
    flow_name TEXT NOT NULL,
    run_mode TEXT NOT NULL,
    status TEXT NOT NULL,
    started_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ,
    details JSONB NOT NULL DEFAULT '{}'::jsonb
);

