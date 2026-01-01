"""
Cloud storage module for BackupForge (S3)
"""
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import os

def save_s3_backup(backup_file, bucket, region, access_key, secret_key):
    """Save backup file to S3 storage"""
    try:
        # Create S3 client
        s3_client = boto3.client(
            's3',
            region_name=region,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
        
        # Upload the file
        s3_key = os.path.basename(backup_file)
        s3_client.upload_file(backup_file, bucket, s3_key)
        
        # Return the S3 URL
        s3_url = f"s3://{bucket}/{s3_key}"
        return s3_url
    except NoCredentialsError:
        print("Error: AWS credentials not found")
        return None
    except ClientError as e:
        print(f"Error uploading to S3: {str(e)}")
        return None
    except Exception as e:
        print(f"Error saving backup to S3: {str(e)}")
        return None

def retrieve_s3_backup(backup_file_path, bucket, region, access_key, secret_key, local_destination):
    """Retrieve backup file from S3 storage"""
    try:
        # Create S3 client
        s3_client = boto3.client(
            's3',
            region_name=region,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
        
        # Extract the S3 key from the file path
        s3_key = os.path.basename(backup_file_path)
        
        # Download the file
        s3_client.download_file(bucket, s3_key, local_destination)
        
        return True
    except NoCredentialsError:
        print("Error: AWS credentials not found")
        return False
    except ClientError as e:
        print(f"Error downloading from S3: {str(e)}")
        return False
    except Exception as e:
        print(f"Error retrieving backup from S3: {str(e)}")
        return False

def list_s3_backups(bucket, region, access_key, secret_key):
    """List all backup files in S3 storage"""
    try:
        # Create S3 client
        s3_client = boto3.client(
            's3',
            region_name=region,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
        
        # List objects in the bucket
        response = s3_client.list_objects_v2(Bucket=bucket)
        
        backups = []
        if 'Contents' in response:
            for obj in response['Contents']:
                backups.append(obj['Key'])
        
        return backups
    except NoCredentialsError:
        print("Error: AWS credentials not found")
        return []
    except ClientError as e:
        print(f"Error listing S3 backups: {str(e)}")
        return []
    except Exception as e:
        print(f"Error listing S3 backups: {str(e)}")
        return []