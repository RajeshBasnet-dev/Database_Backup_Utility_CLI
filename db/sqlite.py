"""
SQLite database connector for BackupForge
"""
import sqlite3
import os
from pathlib import Path

class SQLiteConnector:
    def __init__(self, database):
        self.database = database
        
        # Validate required parameters
        if not self.database:
            raise ValueError("SQLite connector requires database file path")

    def test_connection(self):
        """Test the SQLite connection"""
        try:
            # Check if the database file exists
            if not os.path.exists(self.database):
                # Create the database file if it doesn't exist
                conn = sqlite3.connect(self.database)
                conn.close()
            
            # Try to connect and run a simple query
            conn = sqlite3.connect(self.database)
            cursor = conn.cursor()
            cursor.execute('SELECT 1')
            conn.close()
            return True
        except Exception:
            return False

    def backup(self, output_file):
        """Create a SQLite backup using SQLite's built-in backup command"""
        if not output_file:
            # Generate a backup filename based on the original database name
            base_name = Path(self.database).stem
            output_file = f"{base_name}_backup_{self._get_timestamp()}.db"
        
        try:
            # Connect to source and destination databases
            source_conn = sqlite3.connect(self.database)
            dest_conn = sqlite3.connect(output_file)
            
            # Perform the backup
            source_conn.backup(dest_conn)
            
            # Close connections
            source_conn.close()
            dest_conn.close()
            
            return output_file
        except Exception as e:
            # Clean up the file if backup failed
            if os.path.exists(output_file):
                os.remove(output_file)
            raise e

    def restore(self, backup_file):
        """Restore a SQLite backup by copying the file"""
        try:
            # Simply copy the backup file to the original location
            # We'll do this by copying the file content
            
            # Connect to source (backup) and destination (original) databases
            source_conn = sqlite3.connect(backup_file)
            dest_conn = sqlite3.connect(self.database)
            
            # Perform the restore (backup from source to destination)
            source_conn.backup(dest_conn)
            
            # Close connections
            source_conn.close()
            dest_conn.close()
            
            return True
        except Exception:
            return False

    def _get_timestamp(self):
        """Get current timestamp for backup filename"""
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")