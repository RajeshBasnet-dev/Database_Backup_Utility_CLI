"""CLI argument parser for BackupForge."""
import argparse
from cli.commands import (
    backup_command,
    restore_command,
    test_connection_command,
    schedule_command,
    list_command,
    verify_command,
)


def create_parser():
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        prog="backupforge",
        description="A command-line database backup utility",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  backupforge backup --db-type mysql --host localhost --port 3306 --username user --password pass --database mydb --manifest
  backupforge restore --db-type postgres --host localhost --file backup.sql
  backupforge test-connection --db-type mongodb --host localhost --port 27017
  backupforge schedule --db-type sqlite --file db.sqlite --interval 60 --manifest
  backupforge list --storage local --path /backups
  backupforge verify --file ./backups/mydb_backup.sql.gz
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    backup_parser = subparsers.add_parser("backup", help="Perform database backup")
    backup_parser.add_argument("--db-type", required=True, choices=["mysql", "postgres", "postgresql", "mongodb", "sqlite"], help="Database type")
    backup_parser.add_argument("--host", help="Database host")
    backup_parser.add_argument("--port", type=int, help="Database port")
    backup_parser.add_argument("--username", help="Database username")
    backup_parser.add_argument("--password", help="Database password")
    backup_parser.add_argument("--database", help="Database name")
    backup_parser.add_argument("--file", help="Backup file path")
    backup_parser.add_argument("--compress", choices=["zip", "gzip"], help="Compression format")
    backup_parser.add_argument("--storage", choices=["local", "s3"], default="local", help="Storage type")
    backup_parser.add_argument("--bucket", help="S3 bucket name (for S3 storage)")
    backup_parser.add_argument("--region", help="AWS region (for S3 storage)")
    backup_parser.add_argument("--access-key", help="AWS access key (for S3 storage)")
    backup_parser.add_argument("--secret-key", help="AWS secret key (for S3 storage)")
    backup_parser.add_argument("--path", help="Local storage path")
    backup_parser.add_argument("--manifest", action="store_true", help="Create cryptographic integrity manifest sidecar")
    backup_parser.set_defaults(func=backup_command)

    restore_parser = subparsers.add_parser("restore", help="Restore database from backup")
    restore_parser.add_argument("--db-type", required=True, choices=["mysql", "postgres", "postgresql", "mongodb", "sqlite"], help="Database type")
    restore_parser.add_argument("--host", help="Database host")
    restore_parser.add_argument("--port", type=int, help="Database port")
    restore_parser.add_argument("--username", help="Database username")
    restore_parser.add_argument("--password", help="Database password")
    restore_parser.add_argument("--database", help="Database name")
    restore_parser.add_argument("--file", required=True, help="Backup file to restore")
    restore_parser.add_argument("--storage", choices=["local", "s3"], default="local", help="Storage type")
    restore_parser.add_argument("--bucket", help="S3 bucket name (for S3 storage)")
    restore_parser.add_argument("--region", help="AWS region (for S3 storage)")
    restore_parser.add_argument("--access-key", help="AWS access key (for S3 storage)")
    restore_parser.add_argument("--secret-key", help="AWS secret key (for S3 storage)")
    restore_parser.add_argument("--path", help="Local storage path")
    restore_parser.set_defaults(func=restore_command)

    test_conn_parser = subparsers.add_parser("test-connection", help="Test database connection")
    test_conn_parser.add_argument("--db-type", required=True, choices=["mysql", "postgres", "postgresql", "mongodb", "sqlite"], help="Database type")
    test_conn_parser.add_argument("--host", help="Database host")
    test_conn_parser.add_argument("--port", type=int, help="Database port")
    test_conn_parser.add_argument("--username", help="Database username")
    test_conn_parser.add_argument("--password", help="Database password")
    test_conn_parser.add_argument("--database", help="Database name")
    test_conn_parser.set_defaults(func=test_connection_command)

    schedule_parser = subparsers.add_parser("schedule", help="Schedule automated backups")
    schedule_parser.add_argument("--db-type", required=True, choices=["mysql", "postgres", "postgresql", "mongodb", "sqlite"], help="Database type")
    schedule_parser.add_argument("--host", help="Database host")
    schedule_parser.add_argument("--port", type=int, help="Database port")
    schedule_parser.add_argument("--username", help="Database username")
    schedule_parser.add_argument("--password", help="Database password")
    schedule_parser.add_argument("--database", help="Database name")
    schedule_parser.add_argument("--interval", type=int, default=60, help="Backup interval in minutes (default: 60)")
    schedule_parser.add_argument("--compress", choices=["zip", "gzip"], help="Compression format")
    schedule_parser.add_argument("--storage", choices=["local", "s3"], default="local", help="Storage type")
    schedule_parser.add_argument("--bucket", help="S3 bucket name (for S3 storage)")
    schedule_parser.add_argument("--region", help="AWS region (for S3 storage)")
    schedule_parser.add_argument("--access-key", help="AWS access key (for S3 storage)")
    schedule_parser.add_argument("--secret-key", help="AWS secret key (for S3 storage)")
    schedule_parser.add_argument("--path", help="Local storage path")
    schedule_parser.add_argument("--manifest", action="store_true", help="Create cryptographic integrity manifest sidecar")
    schedule_parser.set_defaults(func=schedule_command)

    list_parser = subparsers.add_parser("list", help="List existing backups")
    list_parser.add_argument("--storage", choices=["local", "s3"], default="local", help="Storage type")
    list_parser.add_argument("--path", help="Local storage path")
    list_parser.add_argument("--bucket", help="S3 bucket name (for S3 storage)")
    list_parser.add_argument("--region", help="AWS region (for S3 storage)")
    list_parser.add_argument("--access-key", help="AWS access key (for S3 storage)")
    list_parser.add_argument("--secret-key", help="AWS secret key (for S3 storage)")
    list_parser.set_defaults(func=list_command)

    verify_parser = subparsers.add_parser("verify", help="Verify backup integrity using SHA-256 manifest")
    verify_parser.add_argument("--file", required=True, help="Backup file to verify")
    verify_parser.add_argument("--manifest-file", help="Optional manifest path; defaults to <file>.manifest.json")
    verify_parser.set_defaults(func=verify_command)

    return parser
