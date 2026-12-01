#!/usr/bin/env python3
import shutil
import sqlite3
import sys
from pathlib import Path

root = Path(__file__).parent
backups = sorted((root / "backups").glob("library-*.db"))
if not backups:
    raise SystemExit("no backup found")
source = Path(sys.argv[1]) if len(sys.argv) > 1 else backups[-1]
target = root / "data" / "library.db"
with sqlite3.connect(source) as con:
    integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
    rows = con.execute("SELECT COUNT(*) FROM books").fetchone()[0]
if integrity != "ok":
    raise SystemExit("backup integrity failed")
tmp = target.with_suffix(".restore")
shutil.copy2(source, tmp)
tmp.replace(target)
print(f"restored_from={source} rows={rows} integrity={integrity}")
