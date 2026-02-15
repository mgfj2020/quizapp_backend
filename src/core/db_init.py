import sqlite3
import os
from src.core.config import SQLITE_PATH

def init_db():
    if not SQLITE_PATH:
        print("SQLITE_PATH not set in configuration.")
        return

    # Ensure the directory for the database exists
    db_dir = os.path.dirname(SQLITE_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)

    conn = sqlite3.connect(SQLITE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_date TEXT NOT NULL,
            checksum TEXT NOT NULL,
            size INTEGER NOT NULL,
            estado TEXT NOT NULL DEFAULT "activo en espera",
            error TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tabla_contenidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            documento_id INTEGER NOT NULL,
            titulo TEXT NOT NULL,
            pagina_inicio INTEGER,
            pagina_fin INTEGER,
            nivel INTEGER DEFAULT 0,
            id_padre INTEGER,
            FOREIGN KEY (documento_id) REFERENCES documentos (id),
            FOREIGN KEY (id_padre) REFERENCES tabla_contenidos (id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quizzes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            documento_id INTEGER NOT NULL,
            nombre TEXT NOT NULL,
            fecha_creacion TEXT NOT NULL,
            aciertos INTEGER DEFAULT 0,
            total_preguntas INTEGER DEFAULT 0,
            FOREIGN KEY (documento_id) REFERENCES documentos (id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_preguntas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id INTEGER NOT NULL,
            pregunta TEXT NOT NULL,
            opcion_a TEXT NOT NULL,
            opcion_b TEXT NOT NULL,
            opcion_c TEXT NOT NULL,
            opcion_d TEXT NOT NULL,
            respuesta_correcta TEXT NOT NULL,
            respuesta_usuario TEXT,
            explicacion TEXT,
            chapter TEXT,
            sub_chapter TEXT,
            FOREIGN KEY (quiz_id) REFERENCES quizzes (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {SQLITE_PATH}")

if __name__ == "__main__":
    init_db()
