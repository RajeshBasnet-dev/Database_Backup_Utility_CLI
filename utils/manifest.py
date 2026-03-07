"""Backup integrity manifest utilities."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict


BUF_SIZE = 1024 * 1024


def calculate_sha256(file_path: str | Path) -> str:
    """Calculate SHA-256 hash for a file."""
    digest = hashlib.sha256()
    with open(file_path, "rb") as handle:
        while True:
            chunk = handle.read(BUF_SIZE)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _manifest_path_for(backup_file_path: str | Path) -> Path:
    path = Path(backup_file_path)
    return path.with_name(f"{path.name}.manifest.json")


def create_backup_manifest(
    backup_file_path: str | Path,
    db_type: str,
    database: str | None,
    storage_type: str,
    compression: str | None,
) -> str:
    """Create a JSON sidecar manifest describing backup integrity metadata."""
    path = Path(backup_file_path)
    manifest = {
        "backup_file": path.name,
        "backup_path": str(path),
        "size_bytes": path.stat().st_size,
        "sha256": calculate_sha256(path),
        "db_type": db_type,
        "database": database,
        "storage_type": storage_type,
        "compression": compression,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "manifest_version": 1,
    }
    manifest_path = _manifest_path_for(path)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return str(manifest_path)


def verify_backup_manifest(
    backup_file_path: str | Path,
    manifest_file_path: str | Path | None = None,
) -> Dict[str, Any]:
    """Verify a backup file against a manifest and return validation details."""
    backup_path = Path(backup_file_path)
    manifest_path = Path(manifest_file_path) if manifest_file_path else _manifest_path_for(backup_path)

    if not backup_path.exists():
        return {"ok": False, "reason": f"Backup file not found: {backup_path}"}

    if not manifest_path.exists():
        return {"ok": False, "reason": f"Manifest file not found: {manifest_path}"}

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    actual_size = backup_path.stat().st_size
    actual_hash = calculate_sha256(backup_path)

    expected_size = manifest.get("size_bytes")
    expected_hash = manifest.get("sha256")

    size_matches = actual_size == expected_size
    hash_matches = actual_hash == expected_hash

    ok = size_matches and hash_matches
    result = {
        "ok": ok,
        "backup_file": str(backup_path),
        "manifest_file": str(manifest_path),
        "size_matches": size_matches,
        "hash_matches": hash_matches,
        "actual_size": actual_size,
        "expected_size": expected_size,
        "actual_sha256": actual_hash,
        "expected_sha256": expected_hash,
    }

    if not ok:
        result["reason"] = "Backup file content differs from manifest metadata"

    return result
