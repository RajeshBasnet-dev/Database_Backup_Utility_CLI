"""
Local storage module for BackupForge
"""
import os
import shutil
from pathlib import Path

def save_local_backup(backup_file, local_path):
    """Save backup file to local storage"""
    try:
        # Create the local path directory if it doesn't exist
        Path(local_path).mkdir(parents=True, exist_ok=True)
        
        # Copy the backup file to the local path
        destination = os.path.join(local_path, os.path.basename(backup_file))
        shutil.copy2(backup_file, destination)
        
        return destination
    except Exception as e:
        print(f"Error saving backup to local storage: {str(e)}")
        return None

def retrieve_local_backup(backup_file_path, local_path):
    """Retrieve backup file from local storage"""
    try:
        # Construct the full path to the backup file
        full_path = os.path.join(local_path, backup_file_path)
        
        if os.path.exists(full_path):
            return full_path
        else:
            # If the path is already absolute or relative to current directory, check that
            if os.path.exists(backup_file_path):
                return backup_file_path
            else:
                raise FileNotFoundError(f"Backup file not found: {full_path}")
    except Exception as e:
        print(f"Error retrieving backup from local storage: {str(e)}")
        return None

def list_local_backups(local_path):
    """List all backup files in local storage"""
    try:
        backups = []
        
        if os.path.exists(local_path):
            for item in os.listdir(local_path):
                item_path = os.path.join(local_path, item)
                if os.path.isfile(item_path):
                    backups.append(item)
        
        return backups
    except Exception as e:
        print(f"Error listing local backups: {str(e)}")
        return []