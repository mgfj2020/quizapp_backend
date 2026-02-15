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
    
    # Create quizzes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documento_quizzes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            documento_id INTEGER NOT NULL,
            pregunta TEXT NOT NULL,
            opcion_a TEXT NOT NULL,
            opcion_b TEXT NOT NULL,
            opcion_c TEXT NOT NULL,
            opcion_d TEXT NOT NULL,
            respuesta_correctA TEXT NOT NULL,
            explicacion TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (documento_id) REFERENCES documentos (id)
        )
    ''')
    
    conn.commit()
    print("Table 'documento_quizzes' created successfully.")
    
    conn.close()
except Exception as e:
    print(f"Migration failed: {e}")
    sys.exit(1)
