import boto3
import json
import time

athena = boto3.client("athena")
s3 = boto3.client("s3")

DATABASE = "log_analytics"
TABLE = "logs"

OUTPUT_BUCKET = "serverless-log-analytics"
OUTPUT_KEY = "dashboard/latest.json"

ATHENA_OUTPUT = "s3://serverless-log-analytics/athena-results/"

QUERY_404 = f"""
SELECT clientip, COUNT(*) AS error_404_count
FROM {TABLE}
WHERE response = '404'
GROUP BY clientip
HAVING COUNT(*) > 10
ORDER BY error_404_count DESC
LIMIT 20;
"""

QUERY_SPIKE = f"""
SELECT
  clientip,
  date_trunc(
    'minute',
    parse_datetime(
      regexp_replace(timestamp, '\\\\[|\\\\]', ''),
      'dd/MMM/yyyy:HH:mm:ss Z'
    )
  ) AS minute_window,
  COUNT(*) AS request_count
FROM {TABLE}
GROUP BY
  clientip,
  date_trunc(
    'minute',
    parse_datetime(
      regexp_replace(timestamp, '\\\\[|\\\\]', ''),
      'dd/MMM/yyyy:HH:mm:ss Z'
    )
  )
HAVING COUNT(*) > 30
ORDER BY request_count DESC
LIMIT 20;
"""

def run_query(query):

    response = athena.start_query_execution(
        QueryString=query,
        QueryExecutionContext={"Database": DATABASE},
        ResultConfiguration={"OutputLocation": ATHENA_OUTPUT},
    )

    query_id = response["QueryExecutionId"]

    while True:
        status = athena.get_query_execution(QueryExecutionId=query_id)[
            "QueryExecution"
        ]["Status"]["State"]

        if status in ["SUCCEEDED", "FAILED", "CANCELLED"]:
            break

        time.sleep(2)

    if status != "SUCCEEDED":
        return []

    results = athena.get_query_results(QueryExecutionId=query_id)
    return results["ResultSet"]["Rows"][1:]


def lambda_handler(event, context):

    rows_404 = run_query(QUERY_404)
    rows_spike = run_query(QUERY_SPIKE)

    high_404_ips = []
    traffic_spikes = []

    for row in rows_404:
        ip = row["Data"][0]["VarCharValue"]
        count = int(row["Data"][1]["VarCharValue"])

        high_404_ips.append(
            {
                "ip": ip,
                "error_404_count": count
            }
        )

    for row in rows_spike:
        ip = row["Data"][0]["VarCharValue"]
        minute = row["Data"][1]["VarCharValue"]
        count = int(row["Data"][2]["VarCharValue"])

        traffic_spikes.append(
            {
                "ip": ip,
                "minute_window": minute,
                "requests_per_minute": count
            }
        )

    output = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "generated_epoch": int(time.time()),
        "high_404_ips": high_404_ips,
        "traffic_spikes": traffic_spikes
    }

    s3.put_object(
        Bucket=OUTPUT_BUCKET,
        Key=OUTPUT_KEY,
        Body=json.dumps(output),
        ContentType="application/json"
    )

    return {
        "status": "Success",
        "high_404_ips_found": len(high_404_ips),
        "traffic_spikes_found": len(traffic_spikes),
    }