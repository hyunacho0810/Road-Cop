import os
import logging
from dotenv import load_dotenv
import boto3
from botocore.exceptions import ClientError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# S3 Configuration
aws_access_key_id = os.getenv('AWS_ACCESS_KEY_ID')
aws_secret_access_key = os.getenv('AWS_SECRET_ACCESS_KEY')
bucket_name = os.getenv('AWS_S3_BUCKET_NAME')
region = os.getenv('AWS_REGION', 'ap-northeast-2')

logger.info(f"Bucket Name: {bucket_name}")
logger.info(f"Region: {region}")

# Create S3 client
try:
    if not all([aws_access_key_id, aws_secret_access_key, bucket_name]):
        logger.warning("Some AWS credentials are missing")
        s3_client = boto3.client('s3', region_name=region)
    else:
        s3_client = boto3.client(
            's3',
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            region_name=region
        )

    # Check file existence
    s3_key = '2025/11/14/violation_9_scene.jpg'
    try:
        s3_client.head_object(Bucket=bucket_name, Key=s3_key)
        logger.info(f"File {s3_key} exists in bucket {bucket_name}")
        print(f"File exists: True")
    except ClientError as e:
        if e.response['Error']['Code'] == '404':
            logger.info(f"File {s3_key} does not exist in bucket {bucket_name}")
            print(f"File exists: False")
        else:
            logger.error(f"Unexpected error checking file existence: {e}")
            print(f"Error: {e}")

except Exception as e:
    logger.error(f"Unexpected error: {e}")
    print(f"Error: {e}")