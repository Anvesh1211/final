"""Dump all SQLite data (users + reports) as human-readable text.

Usage:
    python dump_db.py
"""
import json
import sqlite3
from pathlib import Path

DB_PATH = Path("data/app.db")


def main() -> None:
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        print("==================== USERS ====================")
        cur = conn.execute("SELECT * FROM users ORDER BY id")
        rows = cur.fetchall()
        if not rows:
            print("(no users)")
        else:
            for row in rows:
                d = dict(row)
                print(f"ID: {d['id']}")
                print(f"  Name   : {d['name']}")
                print(f"  Email  : {d['email']}")
                print(f"  USN    : {d.get('usn')}")
                print(f"  Created: {d['created_at']}")
                print("-")

        print("\n==================== REPORTS ====================")
        try:
            cur = conn.execute("SELECT * FROM reports ORDER BY id")
            rows = cur.fetchall()
        except sqlite3.OperationalError:
            rows = []

        if not rows:
            print("(no reports)")
        else:
            for row in rows:
                d = dict(row)
                print(f"ID: {d['id']}")
                print(f"  User ID     : {d.get('user_id')}")
                print(f"  Report ID   : {d.get('report_id')}")
                print(f"  PDF URL     : {d.get('pdf_url')}")
                print(f"  Share URL   : {d.get('share_url')}")
                print(f"  Created     : {d.get('created_at')}")

                # Pretty-print JSON fields if present
                for field in ("estimation_result", "input_data", "extracted_bill_data"):
                    if field in d and d[field]:
                        print(f"  {field}:")
                        try:
                            obj = json.loads(d[field])
                            pretty = json.dumps(obj, indent=2, ensure_ascii=False)
                            for line in pretty.splitlines():
                                print("    " + line)
                        except Exception as e:
                            print(f"    (invalid JSON: {e})")
                print("-")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
