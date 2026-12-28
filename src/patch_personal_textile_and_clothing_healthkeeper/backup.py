"""Consistent SQLite backups with post-copy integrity verification."""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

def create_backup(database_path: str | Path, destination: str | Path) -> dict[str, str | int]:
    source_path = Path(database_path).expanduser().resolve()
    target_path = Path(destination).expanduser().resolve()
    if source_path == target_path:
        raise ValueError("backup destination must differ from the active database")
    if not source_path.exists():
        raise FileNotFoundError(f"database does not exist: {source_path}")
    target_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = target_path.with_name(target_path.name + ".tmp")
    if temporary_path.exists():
        temporary_path.unlink()
    source = sqlite3.connect(str(source_path), timeout=10.0)
    target = sqlite3.connect(str(temporary_path))
    try:
        source.backup(target)
        result = str(target.execute("PRAGMA integrity_check").fetchone()[0])
        if result != "ok":
            raise RuntimeError(f"backup integrity check failed: {result}")
    except Exception:
        target.close()
        source.close()
        temporary_path.unlink(missing_ok=True)
        raise
    else:
        target.close()
        source.close()
    os.replace(temporary_path, target_path)
    try:
        target_path.chmod(0o600)
    except OSError:
        pass
    return {"path": str(target_path), "integrity": "ok", "size_bytes": target_path.stat().st_size}
