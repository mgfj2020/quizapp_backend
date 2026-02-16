import os
import sqlite3
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Definir la raíz del proyecto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_env_path(name, default=None):
    value = os.getenv(name, default)
    if value and not os.path.isabs(value):
        return os.path.abspath(os.path.join(BASE_DIR, value))
    return value

# --- Variables de Entorno ---
UPLOAD_DIR = get_env_path('UPLOAD_DIR', '../storage')
SQLITE_PATH = get_env_path('SQLITE_PATH', '../databases/database.sqlite')
CHROMA_PATH = get_env_path('CHROMA_PATH', '../databases/chroma_db')

# Redis (Solo para comunicación con el Worker)
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_USERNAME = os.getenv('REDIS_USERNAME', 'default')
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD')
REDIS_DB = int(os.getenv('REDIS_DB', 0))

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def init_resources():
    """
    Inicializa los recursos necesarios al arrancar la aplicación:
    - Directorios de almacenamiento.
    - Tablas de SQLite.
    - Inicialización de ChromaDB.
    """
    print("🚀 Inicializando recursos del sistema...")

    # 1. Asegurar directorios de base
    for path in [UPLOAD_DIR, os.path.dirname(SQLITE_PATH), os.path.dirname(CHROMA_PATH)]:
        if path and not os.path.exists(path):
            os.makedirs(path, exist_ok=True)
            print(f"✅ Directorio creado: {path}")

    # 2. Inicializar SQLite
    if SQLITE_PATH:
        try:
            conn = sqlite3.connect(SQLITE_PATH)
            cursor = conn.cursor()
            
            # Tabla de Documentos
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

            # Tabla de Contenidos (TOC)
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

            # Tabla de Quizzes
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

            # NUEVA: Tabla de relación entre Quiz y Temas de la TOC
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS quiz_temas (
                    quiz_id INTEGER NOT NULL,
                    tema_id INTEGER NOT NULL,
                    PRIMARY KEY (quiz_id, tema_id),
                    FOREIGN KEY (quiz_id) REFERENCES quizzes (id),
                    FOREIGN KEY (tema_id) REFERENCES tabla_contenidos (id)
                )
            ''')

            # Tabla de Preguntas de Quiz (Actualizada con tema_id)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS quiz_preguntas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    quiz_id INTEGER NOT NULL,
                    tema_id INTEGER, -- Vincular cada pregunta a un tema específico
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
                    FOREIGN KEY (quiz_id) REFERENCES quizzes (id),
                    FOREIGN KEY (tema_id) REFERENCES tabla_contenidos (id)
                )
            ''')

            # --- Migraciones automáticas (Check de columnas) ---
            # Verificar si existe tema_id en quiz_preguntas (para bases de datos antiguas)
            cursor.execute("PRAGMA table_info(quiz_preguntas)")
            columns = [column[1] for column in cursor.fetchall()]
            if "tema_id" not in columns:
                print("🔄 Migrando tabla quiz_preguntas: Agregando columna tema_id...")
                cursor.execute("ALTER TABLE quiz_preguntas ADD COLUMN tema_id INTEGER REFERENCES tabla_contenidos(id)")
            
            conn.commit()
            conn.close()
            print(f"✅ SQLite inicializado y verificado correctamente en {SQLITE_PATH}")
        except Exception as e:
            print(f"❌ Error inicializando SQLite: {e}")

    # 3. Inicializar ChromaDB
    if CHROMA_PATH:
        try:
            import chromadb
            client = chromadb.PersistentClient(path=CHROMA_PATH)
            # Intentamos obtener o crear la colección principal (alineada con ETL)
            client.get_or_create_collection(name="pdf_documents")
            print(f"✅ ChromaDB inicializado en {CHROMA_PATH}")
        except ImportError:
            # Si no está instalado, al menos aseguramos que el directorio exista para el worker
            if not os.path.exists(CHROMA_PATH):
                os.makedirs(CHROMA_PATH, exist_ok=True)
            print("⚠️ chromadb no está instalado en el backend. Se aseguró el directorio para el worker.")
        except Exception as e:
            print(f"❌ Error inicializando ChromaDB: {e}")
