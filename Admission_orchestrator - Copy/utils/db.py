import os
import sqlite3
from typing import Dict, Any, Optional

DB_PATH = "admission.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS applicants (
            applicant_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            program TEXT NOT NULL,
            gpa REAL,
            ielts REAL,
            extras TEXT
        )
    """)
    conn.commit()
    conn.close()


def upsert_applicant(app: Dict[str, Any]):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO applicants (applicant_id, name, email, program, gpa, ielts, extras)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(applicant_id) DO UPDATE SET
        name=excluded.name,
        email=excluded.email,
        program=excluded.program,
        gpa=excluded.gpa,
        ielts=excluded.ielts,
        extras=excluded.extras
        """,
        (
            app.get("applicant_id"),
            app.get("name"),
            app.get("email"),
            app.get("program"),
            float(app.get("gpa") or 0.0),
            float(app.get("ielts") or 0.0),
            str(app.get("extras") or {}),
        ),
    )
    conn.commit()
    conn.close()


def get_applicant_by_id(applicant_id: str) -> Optional[Dict[str, Any]]:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT applicant_id, name, email, program, gpa, ielts, extras FROM applicants WHERE applicant_id = ?", (applicant_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return {
            "applicant_id": row[0],
            "name": row[1],
            "email": row[2],
            "program": row[3],
            "gpa": row[4],
            "ielts": row[5],
            "extras": row[6],
        }
    return None


def get_applicant_by_email(email: str) -> Optional[Dict[str, Any]]:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT applicant_id, name, email, program, gpa, ielts, extras FROM applicants WHERE email = ?", (email,))
    row = cur.fetchone()
    conn.close()
    if row:
        return {
            "applicant_id": row[0],
            "name": row[1],
            "email": row[2],
            "program": row[3],
            "gpa": row[4],
            "ielts": row[5],
            "extras": row[6],
        }
    return None

