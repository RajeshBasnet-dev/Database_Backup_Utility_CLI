"""
MySQL database connector for BackupForge
"""
import subprocess
import os
from pathlib import Path

class MySQLConnector:
    def __init__(self, host, port, username, password, database):
        self.host = host or 'localhost'
        self.port = port or 3306
        self.username = username
        self.password = password
        self.database = database
        
        # Validate required parameters
        if not all([self.username, self.password, self.database]):
            raise ValueError("MySQL connector requires username, password, and database")

    def test_connection(self):
        """Test the MySQL connection"""
        try:
            # Use mysqladmin to test the connection
            cmd = [
                'mysqladmin',
                f'-h{self.host}',
                f'-P{self.port}',
                f'-u{self.username}',
                f'-p{self.password}',
                'status'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0
        except Exception:
            return False

    def backup(self, output_file):
        """Create a MySQL backup using mysqldump"""
        if not output_file:
            output_file = f"{self.database}_backup_{self._get_timestamp()}.sql"
        
        try:
            cmd = [
                'mysqldump',
                f'-h{self.host}',
                f'-P{self.port}',
                f'-u{self.username}',
                f'-p{self.password}',
                '--routines',
                '--triggers',
                self.database
            ]
            
            with open(output_file, 'w', encoding='utf-8') as f:
                result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True)
                
            if result.returncode == 0:
                return output_file
            else:
                # Clean up the file if backup failed
                if os.path.exists(output_file):
                    os.remove(output_file)
                return None
        except Exception as e:
            # Clean up the file if backup failed
            if os.path.exists(output_file):
                os.remove(output_file)
            raise e

    def restore(self, backup_file):
        """Restore a MySQL backup using mysql"""
        try:
            cmd = [
                'mysql',
                f'-h{self.host}',
                f'-P{self.port}',
                f'-u{self.username}',
                f'-p{self.password}',
                self.database
            ]
            
            with open(backup_file, 'r', encoding='utf-8') as f:
                result = subprocess.run(cmd, stdin=f, stderr=subprocess.PIPE, text=True)
                
            return result.returncode == 0
        except Exception:
            return False

    def _get_timestamp(self):
        """Get current timestamp for backup filename"""
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")