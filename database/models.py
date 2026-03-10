import os
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional


# Initialize and query file metadata stored in SQLite.

def _get_connection(database_path: str) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(database_path), exist_ok=True)
    conn = sqlite3.connect(database_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(database_path: str) -> None:
    with _get_connection(database_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id TEXT NOT NULL,
                filename TEXT NOT NULL,
                s3_key TEXT NOT NULL UNIQUE,
                file_size INTEGER NOT NULL,
                uploaded_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def add_file_metadata(
    database_path: str,
    owner_id: str,
    filename: str,
    s3_key: str,
    file_size: int,
) -> int:
    uploaded_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    with _get_connection(database_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO files (owner_id, filename, s3_key, file_size, uploaded_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (owner_id, filename, s3_key, file_size, uploaded_at),
        )
        conn.commit()
        return int(cursor.lastrowid)


def list_files_by_owner(database_path: str, owner_id: str) -> List[Dict]:
    with _get_connection(database_path) as conn:
        rows = conn.execute(
            """
            SELECT id, owner_id, filename, s3_key, file_size, uploaded_at
            FROM files
            WHERE owner_id = ?
            ORDER BY id DESC
            """,
            (owner_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_file_by_id(database_path: str, file_id: int) -> Optional[Dict]:
    with _get_connection(database_path) as conn:
        row = conn.execute(
            """
            SELECT id, owner_id, filename, s3_key, file_size, uploaded_at
            FROM files
            WHERE id = ?
            """,
            (file_id,),
        ).fetchone()
    return dict(row) if row else None


def delete_file_by_id(database_path: str, file_id: int) -> None:
    with _get_connection(database_path) as conn:
        conn.execute("DELETE FROM files WHERE id = ?", (file_id,))
        conn.commit()
