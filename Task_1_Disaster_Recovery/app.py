#!/usr/bin/env python3
import os
import sqlite3
from flask import Flask, jsonify

app = Flask(__name__)
DB_PATH = os.environ.get("DB_PATH", "data/library.db")
INSTANCE = os.environ.get("INSTANCE_NAME", "primary")


def connection():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


@app.get("/health")
def health():
    try:
        with connection() as con:
            con.execute("SELECT 1").fetchone()
        return jsonify(status="healthy", instance=INSTANCE)
    except Exception as exc:
        return jsonify(status="unhealthy", instance=INSTANCE, error=type(exc).__name__), 503


@app.get("/books")
def books():
    with connection() as con:
        rows = con.execute("SELECT id, title, author FROM books ORDER BY id").fetchall()
    return jsonify(instance=INSTANCE, books=[dict(row) for row in rows])


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5001")), threaded=True)
