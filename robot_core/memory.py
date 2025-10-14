# robot_core/memory.py
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "memory.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

SCHEMA = """
CREATE TABLE IF NOT EXISTS kv (
  key TEXT PRIMARY KEY,
  value TEXT
);
CREATE TABLE IF NOT EXISTS history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  role TEXT,
  text TEXT,
  ts DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

class Memory:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.execute("PRAGMA journal_mode=WAL;")
        for stmt in SCHEMA.strip().split(";"):
            s = stmt.strip()
            if s:
                self.conn.execute(s)
        self.conn.commit()

    def save_kv(self, key: str, value: str):
        self.conn.execute("INSERT OR REPLACE INTO kv(key,value) VALUES(?,?)", (key, value))
        self.conn.commit()

    def get_kv(self, key: str, default=None):
        cur = self.conn.execute("SELECT value FROM kv WHERE key=?", (key,))
        row = cur.fetchone()
        return row[0] if row else default

    def add_history(self, role: str, text: str):
        self.conn.execute("INSERT INTO history(role,text) VALUES(?,?)", (role, text))
        self.conn.commit()

    def recent_history(self, n=10):
        cur = self.conn.execute("SELECT role,text FROM history ORDER BY id DESC LIMIT ?", (n,))
        return list(reversed(cur.fetchall()))

