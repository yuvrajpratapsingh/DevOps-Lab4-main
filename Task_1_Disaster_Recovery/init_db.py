#!/usr/bin/env python3
import sqlite3
from pathlib import Path

db = Path(__file__).parent / "data" / "library.db"
db.parent.mkdir(parents=True, exist_ok=True)
with sqlite3.connect(db) as con:
    con.execute("CREATE TABLE IF NOT EXISTS books (id INTEGER PRIMARY KEY, title TEXT NOT NULL, author TEXT NOT NULL)")
    con.execute("DELETE FROM books")
    con.executemany("INSERT INTO books VALUES (?, ?, ?)", [
        (1, "The DevOps Handbook", "Gene Kim"),
        (2, "Site Reliability Engineering", "Google"),
        (3, "Accelerate", "Nicole Forsgren"),
    ])
    con.commit()
print(f"initialized={db} rows=3 integrity={sqlite3.connect(db).execute('PRAGMA integrity_check').fetchone()[0]}")
