select
  trim(activity_id) as activity_id,
  trim(user_id) as user_id,
  lower(trim(event_type)) as event_type,
  cast(event_time as timestamp) as event_time,
  cast(duration_seconds as int64) as duration_seconds,
  cast(revenue_usd as numeric) as revenue_usd,
  cast(source_updated_at as timestamp) as source_updated_at
from {{ source('raw', 'activity_landing') }}
where activity_id is not null
  and user_id is not null
