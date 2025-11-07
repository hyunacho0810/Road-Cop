import boto3
import os
from dotenv import load_dotenv

load_dotenv()
region = os.getenv('AWS_REGION')
aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID')
aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
bucket_name = os.getenv('S3_BUCKET_NAME')


s3_client = boto3.client('s3',
                         aws_access_key_id=aws_access_key_id,
                         aws_secret_access_key=aws_secret_access_key,
                         region_name=region)

response = s3_client.get_object(Bucket=bucket_name, Key="test.txt")
url = s3_client.generate_presigned_url(
            ClientMethod='get_object',
            Params={
                'Bucket': bucket_name,
                'Key': 'test.txt',
            },
            ExpiresIn=3600
        )
print(url)
