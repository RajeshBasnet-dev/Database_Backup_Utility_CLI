"""
Backup logic for BackupForge
"""
import os
from pathlib import Path
from utils.compression import compress_file
from storage.local import save_local_backup
from storage.cloud import save_s3_backup
from utils.logging import setup_logging

def perform_backup(connector, db_type, output_file, compress_format, 
                   storage_type, local_path, bucket, region, access_key, secret_key):
    """Perform database backup with specified parameters"""
    logger = setup_logging()
    
    try:
        # Perform the database-specific backup
        backup_file = connector.backup(output_file)
        
        if not backup_file:
            logger.error("Database backup failed")
            return None
        
        logger.info(f"Database backup created: {backup_file}")
        
        # Apply compression if requested
        if compress_format:
            compressed_file = compress_file(backup_file, compress_format)
            if compressed_file:
                logger.info(f"Backup compressed to: {compressed_file}")
                # Remove the original uncompressed file
                if os.path.exists(backup_file) and backup_file != compressed_file:
                    os.remove(backup_file)
                backup_file = compressed_file
            else:
                logger.warning("Compression failed, keeping original backup file")
        
        # Store the backup based on storage type
        if storage_type == 'local':
            if not local_path:
                local_path = './backups'
            result = save_local_backup(backup_file, local_path)
        elif storage_type == 's3':
            if not all([bucket, region, access_key, secret_key]):
                raise ValueError("S3 storage requires bucket, region, access_key, and secret_key")
            result = save_s3_backup(backup_file, bucket, region, access_key, secret_key)
        else:
            raise ValueError(f"Unsupported storage type: {storage_type}")
        
        if result:
            logger.info(f"Backup stored successfully: {result}")
            # Clean up local backup file if it was stored in cloud
            if storage_type == 's3' and os.path.exists(backup_file):
                os.remove(backup_file)
                logger.info(f"Local backup file cleaned up after S3 upload: {backup_file}")
            
            return result
        else:
            logger.error("Failed to store backup")
            return None
            
    except Exception as e:
        logger.error(f"Backup process failed: {str(e)}")
        # Clean up any partial backup files
        if 'backup_file' in locals() and os.path.exists(backup_file):
            os.remove(backup_file)
        raise e

def perform_incremental_backup(connector, db_type, output_file, last_backup_time):
    """Placeholder for incremental backup logic"""
    # This would implement incremental backup functionality
    # For now, we'll just do a full backup
    pass

def perform_differential_backup(connector, db_type, output_file, last_full_backup_time):
    """Placeholder for differential backup logic"""
    # This would implement differential backup functionality
    # For now, we'll just do a full backup
    pass