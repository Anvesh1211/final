"""Migrate the database to add the extracted_bill_data column to reports table"""
import sqlite3
from pathlib import Path

DB_PATH = Path("data/app.db")

def migrate_database():
    """Add extracted_bill_data column to reports table if it doesn't exist"""
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}")
        return
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    
    try:
        # Check if the column already exists
        cursor = conn.execute("PRAGMA table_info(reports)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if "extracted_bill_data" not in columns:
            print("Adding extracted_bill_data column to reports table...")
            conn.execute("ALTER TABLE reports ADD COLUMN extracted_bill_data TEXT")
            conn.commit()
            print("Migration completed successfully")
        else:
            print("Column extracted_bill_data already exists, no migration needed")
    except Exception as e:
        print(f"Migration failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()
