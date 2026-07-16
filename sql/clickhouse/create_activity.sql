CREATE TABLE IF NOT EXISTS analytics.activity_events
(
    event_date Date,
    event_time DateTime64(3, 'UTC'),
    activity_id String,
    user_id String,
    event_type LowCardinality(String),
    duration_seconds UInt32,
    revenue_usd Decimal(12, 2),
    loaded_at DateTime64(3, 'UTC')
)
ENGINE = ReplacingMergeTree(loaded_at)
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_type, user_id, activity_id)
TTL event_date + INTERVAL 18 MONTH;
