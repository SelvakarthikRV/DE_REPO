import boto3,time
from datetime import datetime

ssm = boto3.client("ssm")

INSTANCE_ID = "i-09ee955fcb0faf0b7"   # your EC2 instance
SCRIPT_PATH = "/home/ubuntu/EC2_S3_BRONZE_SILVER_ETL.py"
SPARK_SUBMIT = "/opt/spark/bin/spark-submit"
SPARK_PACK = "--packages org.apache.hadoop:hadoop-aws:3.3.4,com.amazonaws:aws-java-sdk-bundle:1.12.509"

def lambda_handler(event, context):
    try:
        #Extract S3 details
        record = event['Records'][0]    
        bucket = record['s3']['bucket']['name']
        key =  record['s3']['object']['key']
        
        # Ignore folder events
        if key.endswith('/'):
            return {"status": "ignored folder"}
        

        input_path = f"s3a://{bucket}/{key}"
        
        file_name_with_ext = key.split('/')[-1]   # "order.csv"

        # Extract file name
        file_name = file_name_with_ext.split('/')[-1].split('.')[0]
        
        # Extract file format
        file_format = file_name_with_ext.split('.')[-1].lower()
        
       
        # Filter date (example: today)
        # Based on this date data will filtered before writing into s3 silver 		
        filter_date = datetime.today().strftime('%Y-%m-%d')
        
       
        # Build spark-submit command
        command = (       
            f"{SPARK_SUBMIT} {SPARK_PACK} {SCRIPT_PATH} {file_name} {file_format} {filter_date}"
        )
        
        print("Executing command:", command)
        
        # Call EC2 via SSM
        response = ssm.send_command(
            InstanceIds=[INSTANCE_ID],
            DocumentName="AWS-RunShellScript",
            Parameters={
                'commands': [command]
            },
        )

        command_id = response["Command"]["CommandId"]
        print("Command sent, CommandId:", command_id)           

        return {
            "status": "success",
            "input_file": input_path,
            "format": file_format
        }

    except Exception as e:
        print("Error:", str(e))
        return {
            "status": "error",
            "message": str(e)
        }