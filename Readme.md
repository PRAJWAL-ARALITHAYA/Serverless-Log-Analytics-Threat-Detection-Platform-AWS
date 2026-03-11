# Serverless Log Analytics & Threat Detection (AWS)

This project implements a serverless pipeline to analyze web server logs and detect suspicious activity such as reconnaissance scans and traffic spikes.

## Architecture

S3 → Glue → Athena → Lambda → EventBridge → Dashboard

## Features

- Detects high 404 error activity (possible reconnaissance)
- Identifies abnormal request rate spikes
- Fully serverless architecture
- Automated threat detection using scheduled Lambda execution
- Interactive dashboard displaying suspicious IP activity

## AWS Services Used

- Amazon S3
- AWS Glue
- Amazon Athena
- AWS Lambda
- Amazon EventBridge

## Workflow

1. Web server logs are stored in Amazon S3.
2. AWS Glue crawler creates the schema for querying logs.
3. Athena queries analyze the logs to detect anomalies.
4. Lambda runs detection queries and generates results.
5. EventBridge schedules Lambda execution periodically.
6. Results are stored in S3 as JSON and displayed on a dashboard.

## Tech Stack

- AWS (S3, Athena, Glue, Lambda, EventBridge)
- Python
- SQL
- HTML / CSS / JavaScript
