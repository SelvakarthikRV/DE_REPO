# Overview

This mini project implements a serverless-style ETL pipeline using AWS services where:
- New files uploaded to S3 (Bronze layer) trigger a Lambda function
- Lambda sends a command to an EC2 instance via AWS Systems Manager (SSM)
- EC2 runs a PySpark job
- Data is processed and written to a Silver layer in S3

## 🏗️ Architecture

```
S3 (Bronze Bucket)
        │
        ▼
AWS Lambda (Event Trigger)
        │
        ▼
AWS Systems Manager (SSM)
        │
        ▼
EC2 Instance (PySpark + Spark-submit)
        │
        ▼
Processed Data → S3 (Silver Bucket)
```

## ⚙️ Technologies Used

- AWS Lambda (Python 3.12)
- Amazon S3 (Bronze / Silver storage)
- AWS Systems Manager (SSM Run Command)
- Amazon EC2 (Ubuntu)
- Apache Spark (PySpark)
- Hadoop AWS (S3A connector)

## 📂 Project Structure

```
/home/ubuntu/
├── EC2_S3_BRONZE_SILVER_ETL.py   # PySpark ETL script
├── skvenv/                       # Python virtual environment
├── logs/                         # Execution logs
└── jars/                         # AWS/Hadoop dependencies (if used)
```

## 🔄 Workflow

### 1. File Upload
A file is uploaded to S3 Bronze bucket:
```
s3://<bucket>/orders/order.csv
```

### 2. Lambda Trigger
Lambda function: `ETL_S3bronze_to_S3silver_Lambda.py`
- Extracts bucket name and file key
- Builds S3 path
- Sends Spark job command to EC2 via SSM (System Manager)
- Note: Set Lambda timeout to atleast 5-10 seconds

Example command:
```bash
spark-submit ETL_S3bronze_to_S3silver_EC2.py order csv 2026-04-12
```

### 3. EC2 Execution
EC2 instance:
- Runs Spark job using spark-submit
- Reads data from S3 using `s3a://`
- Performs transformations:
  - Date filtering
  - Schema inference
  - Data cleaning

### 4. Output
Processed data is written to Silver layer:
```
s3://<bucket>/silver/processed_etl/
```

## 📊 Logging

Logs are generated at multiple levels:

**Lambda logs:**
- CloudWatch Logs (`/aws/lambda/<function-name>`)
- Shows:
  - SSM command execution
  - Command ID

**EC2 logs:**
- `/home/ubuntu/logs/ETL_S3bronze_to_S3silver_EC2.log`
