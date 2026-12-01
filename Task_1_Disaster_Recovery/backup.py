#!/usr/bin/env python3
import hashlib
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).parent
source = root / "data" / "library.db"
backup_dir = root / "backups"
backup_dir.mkdir(parents=True, exist_ok=True)
target = backup_dir / f"library-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}.db"
with sqlite3.connect(source) as src, sqlite3.connect(target) as dst:
    src.backup(dst)
digest = hashlib.sha256(target.read_bytes()).hexdigest()
print(f"backup={target} bytes={target.stat().st_size} sha256={digest} separated=true")
