"""SQLite persistence for local DawaAI demonstration mode."""
import json, os, sqlite3
from pathlib import Path

DATA_DIR = Path(os.getenv("DAWAAI_DATA_DIR", Path(__file__).resolve().parent / "data"))
DB_PATH = Path(os.getenv("DAWAAI_DB_PATH", DATA_DIR / "dawaai_demo.sqlite3"))

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def initialize():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS prescriptions (id TEXT PRIMARY KEY, data TEXT NOT NULL, image_path TEXT, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS reminders (id TEXT PRIMARY KEY, prescription_id TEXT NOT NULL, data TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS occurrences (id TEXT PRIMARY KEY, reminder_id TEXT NOT NULL, data TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS accessibility_feedback (id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT NOT NULL);
        """)

def save_prescription(record):
    with connect() as db:
        db.execute("INSERT OR REPLACE INTO prescriptions(id,data,image_path,created_at) VALUES(?,?,?,?)", (record["prescription_id"], json.dumps(record), record.get("image_path"), record["created_at"]))

def get_prescription(prescription_id):
    with connect() as db:
        row=db.execute("SELECT data FROM prescriptions WHERE id=?", (prescription_id,)).fetchone()
    return json.loads(row["data"]) if row else None

def list_prescriptions():
    with connect() as db:
        rows=db.execute("SELECT data FROM prescriptions ORDER BY created_at DESC").fetchall()
    return [json.loads(row["data"]) for row in rows]

def save_reminder(reminder):
    with connect() as db:
        db.execute("INSERT OR REPLACE INTO reminders(id,prescription_id,data) VALUES(?,?,?)", (reminder["reminder_id"], reminder["prescription_id"], json.dumps(reminder)))

def list_reminders():
    with connect() as db:
        rows=db.execute("SELECT data FROM reminders").fetchall()
    return [json.loads(row["data"]) for row in rows]

def save_occurrences(reminder_id, occurrences):
    with connect() as db:
        for occurrence in occurrences:
            db.execute("INSERT OR REPLACE INTO occurrences(id,reminder_id,data) VALUES(?,?,?)", (occurrence["occurrence_id"], reminder_id, json.dumps(occurrence)))

def list_occurrences(reminder_id):
    with connect() as db:
        rows=db.execute("SELECT data FROM occurrences WHERE reminder_id=? ORDER BY json_extract(data,'$.scheduled_at')", (reminder_id,)).fetchall()
    return [json.loads(row["data"]) for row in rows]

def update_occurrence(occurrence):
    with connect() as db:
        db.execute("UPDATE occurrences SET data=? WHERE id=?", (json.dumps(occurrence), occurrence["occurrence_id"]))

def save_feedback(feedback):
    with connect() as db:
        db.execute("INSERT INTO accessibility_feedback(data) VALUES(?)", (json.dumps(feedback),))
