import sqlite3
import os
from src.core.config import DB_PATH

def init_db():
    if not DB_PATH:
        print("DB_PATH not set in configuration.")
        return

    # Ensure the directory for the database exists
    db_dir = os.path.dirname(DB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_date TEXT NOT NULL,
            checksum TEXT NOT NULL,
            size INTEGER NOT NULL,
            estado TEXT NOT NULL DEFAULT "activo en espera"
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")

if __name__ == "__main__":
    init_db()
