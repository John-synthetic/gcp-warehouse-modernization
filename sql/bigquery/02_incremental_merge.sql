MERGE `my-project.analytics.fct_activity` AS target
USING (
  SELECT
    activity_id,
    user_id,
    LOWER(event_type) AS event_type,
    event_time,
    DATE(event_time) AS event_date,
    duration_seconds,
    revenue_usd,
    source_updated_at,
    CURRENT_TIMESTAMP() AS loaded_at
  FROM `my-project.raw.activity_landing`
  WHERE DATE(_PARTITIONTIME) >= DATE_SUB(@run_date, INTERVAL 3 DAY)
  QUALIFY ROW_NUMBER() OVER (
    PARTITION BY activity_id
    ORDER BY source_updated_at DESC, ingestion_time DESC
  ) = 1
) AS source
ON target.activity_id = source.activity_id
AND target.event_date >= DATE_SUB(@run_date, INTERVAL 3 DAY)
WHEN MATCHED AND source.source_updated_at >= target.source_updated_at THEN
  UPDATE SET
    user_id = source.user_id,
    event_type = source.event_type,
    event_time = source.event_time,
    event_date = source.event_date,
    duration_seconds = source.duration_seconds,
    revenue_usd = source.revenue_usd,
    source_updated_at = source.source_updated_at,
    loaded_at = source.loaded_at
WHEN NOT MATCHED THEN
  INSERT ROW;
