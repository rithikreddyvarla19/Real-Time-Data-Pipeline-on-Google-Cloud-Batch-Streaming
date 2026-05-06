-- Hourly conversion funnel by device.
SELECT
  event_date,
  event_hour,
  device_type,
  SUM(CASE WHEN event_type = 'page_view' THEN events ELSE 0 END) AS page_views,
  SUM(CASE WHEN event_type = 'add_to_cart' THEN events ELSE 0 END) AS add_to_cart_events,
  SUM(CASE WHEN event_type = 'purchase' THEN events ELSE 0 END) AS purchases,
  SAFE_DIVIDE(SUM(CASE WHEN event_type = 'purchase' THEN events ELSE 0 END), SUM(events)) AS purchase_rate
FROM `PROJECT_ID.ecommerce_analytics.hourly_event_metrics`
GROUP BY event_date, event_hour, device_type
ORDER BY event_date DESC, event_hour DESC;

-- Revenue by country and traffic segment.
SELECT
  event_date,
  country,
  traffic_segment,
  COUNT(*) AS events,
  COUNT(DISTINCT user_id) AS unique_users,
  SUM(revenue) AS revenue
FROM `PROJECT_ID.ecommerce_analytics.fact_clickstream_events`
WHERE event_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
GROUP BY event_date, country, traffic_segment
ORDER BY revenue DESC;

-- Quality operations dashboard.
SELECT
  DATE(rejected_at) AS rejected_date,
  error,
  COUNT(*) AS rejected_records
FROM `PROJECT_ID.ecommerce_analytics.dead_letter_events`,
UNNEST(errors) AS error
GROUP BY rejected_date, error
ORDER BY rejected_date DESC, rejected_records DESC;

