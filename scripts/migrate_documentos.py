import sqlite3
import os
import sys

# Add the project root to sys.path to import from src
sys.path.append(os.getcwd())

try:
    from src.core.config import SQLITE_PATH
    print(f"Using SQLITE_PATH: {SQLITE_PATH}")
    conn = sqlite3.connect(SQLITE_PATH)
    cursor = conn.cursor()
    
    # Check if column exists
    cursor.execute("PRAGMA table_info(documentos)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if "estado" not in columns:
        cursor.execute('ALTER TABLE documentos ADD COLUMN estado TEXT NOT NULL DEFAULT "activo en espera"')
        conn.commit()
        print("Column 'estado' added successfully.")
    else:
        print("Column 'estado' already exists.")
    
    conn.close()
except Exception as e:
    print(f"Migration failed: {e}")
    sys.exit(1)
