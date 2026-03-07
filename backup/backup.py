"""Backup logic for BackupForge."""
import os
from utils.compression import compress_file
from storage.local import save_local_backup
from storage.cloud import save_s3_backup
from utils.logging import setup_logging
from utils.manifest import create_backup_manifest


def perform_backup(
    connector,
    db_type,
    output_file,
    compress_format,
    storage_type,
    local_path,
    bucket,
    region,
    access_key,
    secret_key,
    create_manifest_file=False,
    database_name=None,
):
    """Perform database backup with specified parameters."""
    logger = setup_logging()

    try:
        backup_file = connector.backup(output_file)
        if not backup_file:
            logger.error("Database backup failed")
            return None

        logger.info(f"Database backup created: {backup_file}")

        if compress_format:
            compressed_file = compress_file(backup_file, compress_format)
            if compressed_file:
                logger.info(f"Backup compressed to: {compressed_file}")
                if os.path.exists(backup_file) and backup_file != compressed_file:
                    os.remove(backup_file)
                backup_file = compressed_file
            else:
                logger.warning("Compression failed, keeping original backup file")

        manifest_file = None
        if create_manifest_file:
            manifest_file = create_backup_manifest(
                backup_file,
                db_type=db_type,
                database=database_name,
                storage_type=storage_type,
                compression=compress_format,
            )
            logger.info(f"Backup manifest created: {manifest_file}")

        if storage_type == "local":
            local_path = local_path or "./backups"
            result = save_local_backup(backup_file, local_path)
            if manifest_file:
                save_local_backup(manifest_file, local_path)
        elif storage_type == "s3":
            if not all([bucket, region, access_key, secret_key]):
                raise ValueError("S3 storage requires bucket, region, access_key, and secret_key")
            result = save_s3_backup(backup_file, bucket, region, access_key, secret_key)
            if manifest_file:
                save_s3_backup(manifest_file, bucket, region, access_key, secret_key)
        else:
            raise ValueError(f"Unsupported storage type: {storage_type}")

        if result:
            logger.info(f"Backup stored successfully: {result}")
            if storage_type == "s3":
                if os.path.exists(backup_file):
                    os.remove(backup_file)
                    logger.info(f"Local backup file cleaned up after S3 upload: {backup_file}")
                if manifest_file and os.path.exists(manifest_file):
                    os.remove(manifest_file)
            return result

        logger.error("Failed to store backup")
        return None

    except Exception as e:
        logger.error(f"Backup process failed: {str(e)}")
        if "backup_file" in locals() and os.path.exists(backup_file):
            os.remove(backup_file)
        if "manifest_file" in locals() and manifest_file and os.path.exists(manifest_file):
            os.remove(manifest_file)
        raise e


def perform_incremental_backup(connector, db_type, output_file, last_backup_time):
    """Placeholder for incremental backup logic."""
    pass


def perform_differential_backup(connector, db_type, output_file, last_full_backup_time):
    """Placeholder for differential backup logic."""
    pass
