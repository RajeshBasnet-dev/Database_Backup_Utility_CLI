import json
import tempfile
import unittest
from pathlib import Path

from utils.manifest import create_backup_manifest, verify_backup_manifest


class ManifestTests(unittest.TestCase):
    def test_manifest_creation_and_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            backup = Path(tmp) / "sample.sql"
            backup.write_text("backup-data", encoding="utf-8")

            manifest = create_backup_manifest(
                backup,
                db_type="sqlite",
                database="demo",
                storage_type="local",
                compression=None,
            )

            manifest_data = json.loads(Path(manifest).read_text(encoding="utf-8"))
            self.assertEqual(manifest_data["backup_file"], "sample.sql")

            result = verify_backup_manifest(backup, manifest)
            self.assertTrue(result["ok"])
            self.assertTrue(result["hash_matches"])

    def test_verify_detects_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            backup = Path(tmp) / "sample.sql"
            backup.write_text("backup-data", encoding="utf-8")
            manifest = create_backup_manifest(
                backup,
                db_type="sqlite",
                database="demo",
                storage_type="local",
                compression=None,
            )

            backup.write_text("tampered", encoding="utf-8")
            result = verify_backup_manifest(backup, manifest)
            self.assertFalse(result["ok"])
            self.assertFalse(result["hash_matches"])


if __name__ == "__main__":
    unittest.main()
