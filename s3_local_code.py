import boto3
import os

from awscli.errorhandler import ClientError
from dotenv import load_dotenv

load_dotenv()

def main():
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION_NAME = os.getenv("AWS_REGION")
    AWS_S3_BUCKET = os.getenv("AWS_S3_BUCKET_NAME")
    LOCAL_FILE = r"smartprix-phones.csv"

    try:
        s3_client = boto3.client("s3",
                                 region_name=AWS_REGION_NAME,
                                 aws_access_key_id=AWS_ACCESS_KEY_ID,
                                 aws_secret_access_key=AWS_SECRET_ACCESS_KEY)

        response = s3_client.upload_file(LOCAL_FILE, AWS_S3_BUCKET, "raw_smartphone_data.csv")
        print(f'Upload file Response: {response}')

    except ClientError as e:
        print(e)


if __name__ == '__main__':
    main()