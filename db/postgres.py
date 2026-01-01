"""
PostgreSQL database connector for BackupForge
"""
import subprocess
import os

class PostgresConnector:
    def __init__(self, host, port, username, password, database):
        self.host = host or 'localhost'
        self.port = port or 5432
        self.username = username
        self.password = password
        self.database = database
        
        # Validate required parameters
        if not all([self.username, self.password, self.database]):
            raise ValueError("PostgreSQL connector requires username, password, and database")

    def test_connection(self):
        """Test the PostgreSQL connection"""
        try:
            # Set the PGPASSWORD environment variable for authentication
            env = os.environ.copy()
            env['PGPASSWORD'] = self.password
            
            cmd = [
                'pg_isready',
                '-h', self.host,
                '-p', str(self.port),
                '-U', self.username,
                '-d', self.database
            ]
            
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
            return result.returncode == 0
        except Exception:
            return False

    def backup(self, output_file):
        """Create a PostgreSQL backup using pg_dump"""
        if not output_file:
            output_file = f"{self.database}_backup_{self._get_timestamp()}.sql"
        
        try:
            # Set the PGPASSWORD environment variable for authentication
            env = os.environ.copy()
            env['PGPASSWORD'] = self.password
            
            cmd = [
                'pg_dump',
                '-h', self.host,
                '-p', str(self.port),
                '-U', self.username,
                '-d', self.database,
                '-Fc'  # Custom format for better compression
            ]
            
            with open(output_file, 'wb') as f:
                result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, env=env)
                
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
        """Restore a PostgreSQL backup using pg_restore"""
        try:
            # Set the PGPASSWORD environment variable for authentication
            env = os.environ.copy()
            env['PGPASSWORD'] = self.password
            
            # For custom format dumps, use pg_restore
            if backup_file.endswith('.sql'):
                # For plain SQL dumps
                cmd = [
                    'psql',
                    '-h', self.host,
                    '-p', str(self.port),
                    '-U', self.username,
                    '-d', self.database
                ]
                
                with open(backup_file, 'r', encoding='utf-8') as f:
                    result = subprocess.run(cmd, stdin=f, stderr=subprocess.PIPE, env=env, text=True)
            else:
                # For custom format dumps
                cmd = [
                    'pg_restore',
                    '-h', self.host,
                    '-p', str(self.port),
                    '-U', self.username,
                    '-d', self.database,
                    '--clean',  # Drop objects before recreating
                    '--if-exists',  # Use IF EXISTS when dropping
                    backup_file
                ]
                
                result = subprocess.run(cmd, stderr=subprocess.PIPE, env=env)
                
            return result.returncode == 0
        except Exception:
            return False

    def _get_timestamp(self):
        """Get current timestamp for backup filename"""
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")