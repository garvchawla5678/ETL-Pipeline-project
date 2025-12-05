import boto3
import os
import pandas as pd

from awscli.errorhandler import ClientError
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

def main():
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION_NAME = os.getenv("AWS_REGION")
    AWS_S3_BUCKET = os.getenv("AWS_S3_BUCKET_NAME")

    try:
        s3_client = boto3.client("s3",
                                 region_name=AWS_REGION_NAME,
                                 aws_access_key_id=AWS_ACCESS_KEY_ID,
                                 aws_secret_access_key=AWS_SECRET_ACCESS_KEY)

        obj = s3_client.get_object(Bucket=AWS_S3_BUCKET, Key="smartphones-cleaned.csv")
        df = pd.read_csv(obj['Body'])

        engine = f'postgresql://postgres:{os.getenv("RDS_PASSWORD")}@{os.getenv('RDS_ENDPOINT')}:5432/phones'
        engine = create_engine(engine)

        df.to_sql('smartphones',con=engine,index=False, if_exists='replace', method ='multi')

        print(f"Successfully loaded {len(df)} rows into RDS table 'smartphones'")

    except ClientError as e:
        print(e)


if __name__ == "__main__":
    main()