import sys
import logging
import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import to_date, col, lit

BRONZE = "s3a://sk-bronze-bucket"
SILVER = "s3a://sk-silver-bucket"
log_dir = "/home/ubuntu/logs"

# Read arguments
file_name = sys.argv[1]
file_format = sys.argv[2]
filter_date = sys.argv[3]

os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, "ETL_S3bronze_to_S3silver_EC2.log")

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

#avoid duplicates logging
if not logger.handlers:
   # File handler
   file_handler = logging.FileHandler(log_file)
   file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
   
   # Console handler for SSM to capture logs
   console_handler = logging.StreamHandler()
   console_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
   
   logger.addHandler(file_handler)
   logger.addHandler(console_handler)
   
spark = SparkSession.builder.appName("ec2_s3_bronze_silver-etl") \
         .config("spark.jars.packages", "org.apache.hadoop:hadoop-aws:3.3.4") \
         .config("spark.hadoop.fs.s3a.impl","org.apache.hadoop.fs.s3a.S3AFileSystem") \
          # provide your access and secrete key
         .config("spark.hadoop.fs.s3a.access.key","############") \
         .config("spark.hadoop.fs.s3a.secret.key","############") \
         .config("spark.hadoop.fs.s3a.endpoint", "s3.us-east-2.amazonaws.com") \
         .getOrCreate()

logger.info(f"Starting ETL for file: {file_name}, format: {file_format}, filter_date: {filter_date}") 

# Read file
try:
    if file_format == "csv":
        df = spark.read.csv(f"{BRONZE}/{file_name}.csv", header=True, inferSchema=True)
    elif file_format == "json":
        df = spark.read.json(f"{BRONZE}/{file_name}.json")
    elif file_format == "parquet":
        df = spark.read.parquet(f"{BRONZE}/{file_name}.parquet")
    else:
        raise ValueError(f"Invalid file format: '{file_format}'. Only CSV, JSON, and Parquet are supported.")

    logger.info(f"Successfully read data from {BRONZE}/{file_name}.{file_format}")

except Exception as e:
    logger.error(f"Error reading input file: {e}")
    raise

try:
    date_column = next(c for c in df.columns if "date" in c.lower())
    df = df.withColumn("parsed_date", to_date(col(date_column)))
    df = df.filter(col("parsed_date") <= to_date(lit(filter_date)))
    if not df.rdd.isEmpty():
        df.write.mode("overwrite").parquet(f"{SILVER}/Processed_etl")
        logger.info(f"Data successfully written to {SILVER}/Processed_etl")
    else:
        logger.warning(f"DataFrame is empty. No data written to {SILVER}")
except StopIteration:
    df.write.mode("overwrite").parquet(f"{SILVER}/Processed_etl/no_dates")
    logger.warning(f"No date column found. Data written to {SILVER}/Processed_etl/no_dates")
except Exception as e:
    logger.error(f"Error during processing: {e}")
    raise

logger.info("ETL job completed successfully")
spark.stop()
