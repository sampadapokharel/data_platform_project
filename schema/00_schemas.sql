-- Creates top-level schema structure
-- Run once against the target database during initial setup

CREATE SCHEMA IF NOT EXISTS raw_stage;
CREATE SCHEMA IF NOT EXISTS analytics_dw;