"""
Example usage of BackupForge
"""

def example_mysql_backup():
    """Example of backing up a MySQL database"""
    print("Example: Backup MySQL database")
    print("backupforge backup --db-type mysql --host localhost --port 3306 --username root --password root --database testdb")
    print()

def example_postgres_restore():
    """Example of restoring a PostgreSQL database"""
    print("Example: Restore PostgreSQL database")
    print("backupforge restore --db-type postgres --host localhost --username postgres --password postgres --database testdb --file backup.sql")
    print()

def example_mongodb_s3():
    """Example of backing up MongoDB to S3"""
    print("Example: Backup MongoDB to S3 with compression")
    print("backupforge backup --db-type mongodb --host localhost --username admin --password admin --database testdb --compress zip --storage s3 --bucket my-backups --region us-east-1 --access-key YOUR_ACCESS_KEY --secret-key YOUR_SECRET_KEY")
    print()

def example_sqlite_schedule():
    """Example of scheduling SQLite backups"""
    print("Example: Schedule SQLite backups every 30 minutes")
    print("backupforge schedule --db-type sqlite --database /path/to/database.db --interval 30")
    print()

def example_list_backups():
    """Example of listing backups"""
    print("Example: List local backups")
    print("backupforge list --storage local --path /backups")
    print()
    
    print("Example: List S3 backups")
    print("backupforge list --storage s3 --bucket my-backups --region us-east-1 --access-key YOUR_ACCESS_KEY --secret-key YOUR_SECRET_KEY")
    print()

if __name__ == "__main__":
    print("BackupForge Usage Examples")
    print("=" * 30)
    example_mysql_backup()
    example_postgres_restore()
    example_mongodb_s3()
    example_sqlite_schedule()
    example_list_backups()
    print("For more information, run: backupforge --help")