import polars as pl
from pyiceberg.catalog import load_catalog
from pyiceberg.table.snapshots import Snapshot
import boto3
import os
import json
from dotenv import load_dotenv


# REMOVE ANY AWS PROFILE 
os.environ["AWS_CONFIG_FILE"] = "/dev/null"
os.environ["AWS_SHARED_CREDENTIALS_FILE"] = "/dev/null"
os.environ.pop("AWS_PROFILE", None)
os.environ.pop("AWS_DEFAULT_PROFILE", None)
os.environ.pop("AWS_ACCESS_KEY_ID", None)
os.environ.pop("AWS_SECRET_ACCESS_KEY", None)
os.environ.pop("AWS_SESSION_TOKEN", None)

load_dotenv()

CREDENTIALS = {
"aws_access_key_id"     : os.getenv("AWS_ACCESS_KEY"),
"aws_secret_access_key" : os.getenv("AWS_SECRET_ACCESS_KEY"),
"aws_session_token"     : os.getenv("AWS_SESSION_TOKEN"),
}

def main():
    # Configuration variables
    REGION = "eu-west-1"
    TABLE_BUCKET_ARN = os.getenv("TABLE_BUCKET_ARN")

    # 1. Blindfold the fallback file search to ignore your local ~/.aws/ profiles
    os.environ["AWS_CONFIG_FILE"] = "/dev/null"
    os.environ["AWS_SHARED_CREDENTIALS_FILE"] = "/dev/null"
    os.environ.pop("AWS_PROFILE", None)
    os.environ.pop("AWS_DEFAULT_PROFILE", None)

    # 2. Inject explicit environment variables inside the runtime memory.
    # PyIceberg's internal request signer natively picks these up safely,
    # ensuring self._boto_session never becomes NoneType.
    os.environ["AWS_ACCESS_KEY_ID"] = CREDENTIALS["aws_access_key_id"]
    os.environ["AWS_SECRET_ACCESS_KEY"] = CREDENTIALS["aws_secret_access_key"]
    if CREDENTIALS.get("aws_session_token"):
        os.environ["AWS_SESSION_TOKEN"] = CREDENTIALS["aws_session_token"]

    # Initialize the catalog using the S3 Tables native REST endpoint
    catalog = load_catalog(
        "s3tables_catalog",
        **{
            "type": "rest",
            "uri": f"https://s3tables.{REGION}.amazonaws.com/iceberg",
            "warehouse": TABLE_BUCKET_ARN,
            
            # Configure request signing headers for the REST Catalog layer
            "rest.sigv4-enabled": "true",
            "rest.signing-name": "s3tables",
            "rest.signing-region": REGION,
            
            # Configure file engine limits
            "s3.region": REGION,
            "s3.profile-name": "",
        }
    )

    # Load the table metadata
    table = catalog.load_table("telemetry.metrics")
    with open('./snapshots.json', '+w') as fp:
        for snapshot in table.metadata.snapshots:
            json.dump(snapshot.model_dump(), fp)
    
    pl.scan_iceberg(table)
    print('GREAT!')

if __name__ == "__main__":
    main()