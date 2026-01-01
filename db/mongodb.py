"""
MongoDB database connector for BackupForge
"""
import subprocess
import os
from urllib.parse import quote_plus

class MongoDBConnector:
    def __init__(self, host, port, username, password, database):
        self.host = host or 'localhost'
        self.port = port or 27017
        self.username = username
        self.password = password
        self.database = database
        
        # Validate required parameters
        if not all([self.username, self.password, self.database]):
            raise ValueError("MongoDB connector requires username, password, and database")

    def test_connection(self):
        """Test the MongoDB connection"""
        try:
            # Construct the MongoDB URI
            uri = self._build_uri()
            
            # Use mongosh to test the connection
            cmd = [
                'mongosh',
                uri,
                '--eval',
                'db.runCommand({ping: 1})'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0
        except Exception:
            # Fallback to mongo if mongosh is not available
            try:
                uri = self._build_uri()
                cmd = [
                    'mongo',
                    uri,
                    '--eval',
                    'db.runCommand({ping: 1})'
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                return result.returncode == 0
            except Exception:
                return False

    def backup(self, output_file):
        """Create a MongoDB backup using mongodump"""
        if not output_file:
            output_file = f"{self.database}_backup_{self._get_timestamp()}"
        
        # Ensure the output is a directory for MongoDB
        if not output_file.endswith('_dump'):
            output_file = f"{output_file}_dump"
        
        try:
            uri = self._build_uri()
            
            cmd = [
                'mongodump',
                '--uri', uri,
                '--db', self.database,
                '--out', output_file
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
                
            if result.returncode == 0:
                return output_file
            else:
                # Clean up the directory if backup failed
                if os.path.exists(output_file):
                    import shutil
                    shutil.rmtree(output_file)
                return None
        except Exception as e:
            # Clean up the directory if backup failed
            if os.path.exists(output_file):
                import shutil
                shutil.rmtree(output_file)
            raise e

    def restore(self, backup_file):
        """Restore a MongoDB backup using mongorestore"""
        try:
            uri = self._build_uri()
            
            # Find the database dump directory within the backup
            db_dir = os.path.join(backup_file, self.database)
            if not os.path.exists(db_dir):
                # If the database name directory doesn't exist, try to find it
                for item in os.listdir(backup_file):
                    item_path = os.path.join(backup_file, item)
                    if os.path.isdir(item_path):
                        db_dir = item_path
                        break
            
            cmd = [
                'mongorestore',
                '--uri', uri,
                '--db', self.database,
                '--drop',  # Drop the existing database before restoring
                db_dir
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            return result.returncode == 0
        except Exception:
            return False

    def _build_uri(self):
        """Build MongoDB connection URI"""
        # URL encode username and password to handle special characters
        encoded_username = quote_plus(self.username)
        encoded_password = quote_plus(self.password)
        
        return f"mongodb://{encoded_username}:{encoded_password}@{self.host}:{self.port}/{self.database}"

    def _get_timestamp(self):
        """Get current timestamp for backup filename"""
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")