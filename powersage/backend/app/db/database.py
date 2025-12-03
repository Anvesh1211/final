"""SQLite Database"""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
from contextlib import contextmanager

from ..core.config import settings

DB_PATH = Path(settings.SQLITE_DB_PATH)


def init_db():
    try:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        print(f"Database path: {DB_PATH}")
        with get_db() as conn:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                usn TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                report_id TEXT NOT NULL,
                pdf_url TEXT,
                share_url TEXT,
                estimation_result TEXT,
                input_data TEXT,
                extracted_bill_data TEXT,
                created_at TEXT NOT NULL
            );
            
            -- Add extracted_bill_data column if it doesn't exist
            PRAGMA table_info(reports);
            
        """)
        print("Database initialized successfully")
    except Exception as e:
        print(f"Database initialization error: {e}")


@contextmanager
def get_db():
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            print(f"Database error: {e}")
            raise
        finally:
            conn.close()
    except Exception as e:
        print(f"Failed to connect to database: {e}")
        raise


def create_user(name: str, email: str, password_hash: str, usn: Optional[str] = None) -> Dict[str, Any]:
    created_at = datetime.utcnow().isoformat()
    try:
        with get_db() as conn:
            cursor = conn.execute(
                "INSERT INTO users (name, email, password_hash, usn, created_at) VALUES (?, ?, ?, ?, ?)",
                (name, email.lower(), password_hash, usn, created_at)
            )
            user_id = cursor.lastrowid
            if not user_id:
                print("Failed to get user_id after insertion")
                return None
            
        # Get the newly created user
        user = get_user_by_id(user_id)
        if not user:
            print(f"Failed to retrieve user after creation, id: {user_id}")
        return user
    except Exception as e:
        print(f"Error creating user: {e}")
        raise


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    if not email:
        return None
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email,)).fetchone()
        return dict(row) if row else None
    except Exception as e:
        print(f"Error getting user by email: {e}")
        return None


def get_user_by_id(user_id) -> Optional[Dict[str, Any]]:
    if not user_id:
        return None
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        print(f"Invalid user_id format: {user_id}")
        return None
    
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not row:
            print(f"No user found with id: {user_id}")
        return dict(row) if row else None
    except Exception as e:
        print(f"Error getting user by id: {e}")
        return None


def serialize_user(user: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": str(user["id"]),
        "name": user["name"],
        "email": user["email"],
        "usn": user.get("usn"),
        "created_at": user["created_at"],
    }


# Custom JSON encoder to handle datetime objects
class DateTimeEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

def save_report(report_id: str, pdf_url: str, share_url: str, estimation_result: dict, input_data: dict, extracted_bill_data: dict = None, user=None, **kwargs) -> str:
    created_at = datetime.utcnow().isoformat()
    user_id = user["id"] if user else None
    
    try:
        # Convert dictionaries to JSON strings with custom encoder for datetime objects
        estimation_result_json = json.dumps(estimation_result, cls=DateTimeEncoder)
        input_data_json = json.dumps(input_data, cls=DateTimeEncoder)
        extracted_bill_data_json = json.dumps(extracted_bill_data, cls=DateTimeEncoder) if extracted_bill_data else None
        
        with get_db() as conn:
            # Check if the extracted_bill_data column exists
            cursor = conn.execute("PRAGMA table_info(reports)")
            columns = [col[1] for col in cursor.fetchall()]
            
            if "extracted_bill_data" in columns:
                cursor = conn.execute(
                    "INSERT INTO reports (user_id, report_id, pdf_url, share_url, estimation_result, input_data, extracted_bill_data, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (user_id, report_id, pdf_url, share_url, estimation_result_json, input_data_json, 
                     extracted_bill_data_json, created_at)
                )
            else:
                # Fallback to old schema if column doesn't exist
                cursor = conn.execute(
                    "INSERT INTO reports (user_id, report_id, pdf_url, share_url, estimation_result, input_data, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (user_id, report_id, pdf_url, share_url, estimation_result_json, input_data_json, created_at)
                )
            
            report_id = cursor.lastrowid
            print(f"Report saved with ID: {report_id}")
            return str(report_id)
    except Exception as e:
        print(f"Error saving report: {e}")
        raise
