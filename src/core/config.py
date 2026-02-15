
import os
from dotenv import load_dotenv

load_dotenv()



# Definir la raíz del proyecto (directorio donde está el .env)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_env_path(name, default=None):
    value = os.getenv(name, default)
    if value and not os.path.isabs(value):
        return os.path.abspath(os.path.join(BASE_DIR, value))
    return value

UPLOAD_DIR = get_env_path('UPLOAD_DIR')
if not UPLOAD_DIR:
    raise RuntimeError("Falta la variable de entorno UPLOAD_DIR")

SQLITE_PATH = get_env_path('SQLITE_PATH')
CHROMA_PATH = get_env_path('CHROMA_PATH', 'chroma_db')
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_USERNAME = os.getenv('REDIS_USERNAME', 'default')
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD')
REDIS_DB = int(os.getenv('REDIS_DB', 0))
