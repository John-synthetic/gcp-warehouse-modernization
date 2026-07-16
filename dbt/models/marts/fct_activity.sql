{{ config(
    unique_key='activity_id',
    partition_by={"field": "event_date", "data_type": "date"},
    cluster_by=["event_type", "user_id"]
) }}

select
  activity_id,
  user_id,
  event_type,
  event_time,
  date(event_time) as event_date,
  duration_seconds,
  revenue_usd,
  source_updated_at,
  current_timestamp() as loaded_at
from {{ ref('stg_activity') }}

{% if is_incremental() %}
where date(event_time) >= date_sub(current_date(), interval 3 day)
{% endif %}

qualify row_number() over (
  partition by activity_id
  order by source_updated_at desc
) = 1
