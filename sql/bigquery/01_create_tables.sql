CREATE SCHEMA IF NOT EXISTS `my-project.analytics`
OPTIONS(location = "US");

CREATE TABLE IF NOT EXISTS `my-project.analytics.fct_activity` (
  activity_id STRING NOT NULL,
  user_id STRING NOT NULL,
  event_type STRING NOT NULL,
  event_time TIMESTAMP NOT NULL,
  event_date DATE NOT NULL,
  duration_seconds INT64,
  revenue_usd NUMERIC,
  source_updated_at TIMESTAMP,
  loaded_at TIMESTAMP NOT NULL
)
PARTITION BY event_date
CLUSTER BY event_type, user_id;
