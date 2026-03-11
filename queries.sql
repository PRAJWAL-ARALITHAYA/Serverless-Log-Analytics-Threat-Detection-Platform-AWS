-- High 404 Error Detection (Reconnaissance)

SELECT clientip, COUNT(*) AS error_404_count
FROM log_analytics.logs
WHERE response = '404'
GROUP BY clientip
HAVING COUNT(*) > 10
ORDER BY error_404_count DESC
LIMIT 20;



-- Traffic Spike Detection (High Request Rate)

SELECT
  clientip,
  date_trunc(
    'minute',
    parse_datetime(
      regexp_replace(timestamp, '\\[|\\]', ''),
      'dd/MMM/yyyy:HH:mm:ss Z'
    )
  ) AS minute_window,
  COUNT(*) AS request_count
FROM log_analytics.logs
GROUP BY
  clientip,
  date_trunc(
    'minute',
    parse_datetime(
      regexp_replace(timestamp, '\\[|\\]', ''),
      'dd/MMM/yyyy:HH:mm:ss Z'
    )
  )
HAVING COUNT(*) > 30
ORDER BY request_count DESC
LIMIT 20;