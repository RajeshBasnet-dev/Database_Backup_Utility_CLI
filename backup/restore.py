"""
Restore logic for BackupForge
"""
import os
import tempfile
from pathlib import Path
from utils.compression import decompress_file
from storage.local import retrieve_local_backup
from storage.cloud import retrieve_s3_backup
from utils.logging import setup_logging

def perform_restore(connector, db_type, backup_file_path, 
                    storage_type, local_path, bucket, region, access_key, secret_key):
    """Perform database restore with specified parameters"""
    logger = setup_logging()
    
    temp_file = None
    
    try:
        # Retrieve the backup file based on storage type
        if storage_type == 'local':
            if not local_path:
                local_path = './backups'
            # For local storage, backup_file_path is the actual file path
            local_backup_file = retrieve_local_backup(backup_file_path, local_path)
        elif storage_type == 's3':
            if not all([bucket, region, access_key, secret_key]):
                raise ValueError("S3 storage requires bucket, region, access_key, and secret_key")
            
            # Download the backup file from S3 to a temporary location
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.basename(backup_file_path)) as tmp_file:
                temp_file = tmp_file.name
            
            success = retrieve_s3_backup(backup_file_path, bucket, region, access_key, secret_key, temp_file)
            if not success:
                raise Exception("Failed to download backup from S3")
            local_backup_file = temp_file
        else:
            raise ValueError(f"Unsupported storage type: {storage_type}")
        
        # Check if the file is compressed and decompress if needed
        decompressed_file = None
        if is_compressed(local_backup_file):
            logger.info(f"Backup file appears to be compressed, decompressing: {local_backup_file}")
            decompressed_file = decompress_file(local_backup_file)
            if not decompressed_file:
                raise Exception("Failed to decompress backup file")
            restore_file = decompressed_file
        else:
            restore_file = local_backup_file
        
        logger.info(f"Starting restore from: {restore_file}")
        
        # Perform the database-specific restore
        success = connector.restore(restore_file)
        
        if success:
            logger.info("Database restore completed successfully")
            return True
        else:
            logger.error("Database restore failed")
            return False
            
    except Exception as e:
        logger.error(f"Restore process failed: {str(e)}")
        raise e
    finally:
        # Clean up temporary files
        if temp_file and os.path.exists(temp_file):
            os.remove(temp_file)
        if 'decompressed_file' in locals() and decompressed_file and os.path.exists(decompressed_file):
            os.remove(decompressed_file)

def is_compressed(file_path):
    """Check if a file is compressed based on its extension"""
    compressed_extensions = ['.zip', '.gz', '.tar.gz', '.bz2']
    return any(file_path.lower().endswith(ext) for ext in compressed_extensions)

def selective_restore(connector, db_type, backup_file_path, tables_or_collections):
    """Placeholder for selective restore logic"""
    # This would implement selective restore functionality
    # For specific tables (SQL) or collections (MongoDB)
    pass