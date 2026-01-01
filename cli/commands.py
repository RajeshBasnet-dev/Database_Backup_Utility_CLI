"""
CLI command implementations for BackupForge
"""
import os
import sys
from pathlib import Path
from utils.logging import setup_logging
from db.mysql import MySQLConnector
from db.postgres import PostgresConnector
from db.mongodb import MongoDBConnector
from db.sqlite import SQLiteConnector
from backup.backup import perform_backup
from backup.restore import perform_restore
from storage.local import list_local_backups
from storage.cloud import list_s3_backups
from utils.notify import send_backup_completion_notification, send_restore_completion_notification
import schedule
import time
import threading

def get_db_connector(db_type, host, port, username, password, database):
    """Get the appropriate database connector based on db_type"""
    if db_type.lower() in ['mysql']:
        return MySQLConnector(host, port, username, password, database)
    elif db_type.lower() in ['postgres', 'postgresql']:
        return PostgresConnector(host, port, username, password, database)
    elif db_type.lower() == 'mongodb':
        return MongoDBConnector(host, port, username, password, database)
    elif db_type.lower() == 'sqlite':
        return SQLiteConnector(database)
    else:
        raise ValueError(f"Unsupported database type: {db_type}")

def backup_command(args):
    """Handle the backup command"""
    logger = setup_logging()
    logger.info(f"Starting backup for {args.db_type} database: {args.database}")
    
    try:
        # Get the database connector
        connector = get_db_connector(
            args.db_type, args.host, args.port, 
            args.username, args.password, args.database
        )
        
        # Test connection first
        if not connector.test_connection():
            logger.error("Failed to connect to the database")
            print("Error: Failed to connect to the database")
            return 1
        
        # Perform the backup
        result = perform_backup(
            connector, args.db_type, args.file, args.compress,
            args.storage, args.path, args.bucket, args.region,
            args.access_key, args.secret_key
        )
        
        if result:
            logger.info(f"Backup completed successfully: {result}")
            print(f"Backup completed successfully: {result}")
            # Send notification if webhook URL is provided
            webhook_url = os.getenv('SLACK_WEBHOOK_URL')
            send_backup_completion_notification(webhook_url, args.db_type, args.database, 'success')
            return 0
        else:
            logger.error("Backup failed")
            print("Error: Backup failed")
            # Send notification if webhook URL is provided
            webhook_url = os.getenv('SLACK_WEBHOOK_URL')
            send_backup_completion_notification(webhook_url, args.db_type, args.database, 'error')
            return 1
            
    except Exception as e:
        logger.error(f"Backup command failed: {str(e)}")
        print(f"Error: {str(e)}")
        return 1

def restore_command(args):
    """Handle the restore command"""
    logger = setup_logging()
    logger.info(f"Starting restore for {args.db_type} database: {args.database} from {args.file}")
    
    try:
        # Get the database connector
        connector = get_db_connector(
            args.db_type, args.host, args.port, 
            args.username, args.password, args.database
        )
        
        # Test connection first
        if not connector.test_connection():
            logger.error("Failed to connect to the database")
            print("Error: Failed to connect to the database")
            return 1
        
        # Perform the restore
        result = perform_restore(
            connector, args.db_type, args.file,
            args.storage, args.path, args.bucket, args.region,
            args.access_key, args.secret_key
        )
        
        if result:
            logger.info("Restore completed successfully")
            print("Restore completed successfully")
            # Send notification if webhook URL is provided
            webhook_url = os.getenv('SLACK_WEBHOOK_URL')
            send_restore_completion_notification(webhook_url, args.db_type, args.database, 'success')
            return 0
        else:
            logger.error("Restore failed")
            print("Error: Restore failed")
            # Send notification if webhook URL is provided
            webhook_url = os.getenv('SLACK_WEBHOOK_URL')
            send_restore_completion_notification(webhook_url, args.db_type, args.database, 'error')
            return 1
            
    except Exception as e:
        logger.error(f"Restore command failed: {str(e)}")
        print(f"Error: {str(e)}")
        return 1

def test_connection_command(args):
    """Handle the test-connection command"""
    logger = setup_logging()
    logger.info(f"Testing connection for {args.db_type} database: {args.database}")
    
    try:
        # Get the database connector
        connector = get_db_connector(
            args.db_type, args.host, args.port, 
            args.username, args.password, args.database
        )
        
        # Test the connection
        if connector.test_connection():
            logger.info("Connection test passed")
            print("Connection test passed: Successfully connected to the database")
            return 0
        else:
            logger.error("Connection test failed")
            print("Connection test failed: Could not connect to the database")
            return 1
            
    except Exception as e:
        logger.error(f"Connection test failed: {str(e)}")
        print(f"Connection test failed: {str(e)}")
        return 1

def schedule_command(args):
    """Handle the schedule command"""
    logger = setup_logging()
    logger.info(f"Scheduling backups for {args.db_type} database: {args.database}")
    
    def run_backup():
        """Function to run the backup"""
        logger.info("Running scheduled backup")
        try:
            # Get the database connector
            connector = get_db_connector(
                args.db_type, args.host, args.port, 
                args.username, args.password, args.database
            )
            
            # Test connection first
            if not connector.test_connection():
                logger.error("Failed to connect to the database for scheduled backup")
                print("Error: Failed to connect to the database for scheduled backup")
                return False
            
            # Perform the backup
            result = perform_backup(
                connector, args.db_type, None, args.compress,
                args.storage, args.path, args.bucket, args.region,
                args.access_key, args.secret_key
            )
            
            if result:
                logger.info(f"Scheduled backup completed successfully: {result}")
                print(f"Scheduled backup completed successfully: {result}")
                return True
            else:
                logger.error("Scheduled backup failed")
                print("Error: Scheduled backup failed")
                return False
                
        except Exception as e:
            logger.error(f"Scheduled backup failed: {str(e)}")
            print(f"Error: {str(e)}")
            return False
    
    # Schedule the backup
    schedule.every(args.interval).minutes.do(run_backup)
    
    print(f"Backup scheduled every {args.interval} minutes. Press Ctrl+C to stop.")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nScheduling stopped by user.")
        return 0

def list_command(args):
    """Handle the list command"""
    logger = setup_logging()
    logger.info("Listing existing backups")
    
    try:
        if args.storage == 'local':
            backups = list_local_backups(args.path)
        elif args.storage == 's3':
            backups = list_s3_backups(
                args.bucket, args.region, args.access_key, args.secret_key
            )
        else:
            raise ValueError(f"Unsupported storage type: {args.storage}")
        
        if backups:
            print("Existing backups:")
            for backup in backups:
                print(f"  - {backup}")
        else:
            print("No backups found.")
            
        return 0
        
    except Exception as e:
        logger.error(f"List command failed: {str(e)}")
        print(f"Error: {str(e)}")
        return 1