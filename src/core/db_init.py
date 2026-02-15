# Este archivo ha sido deprecado. 
# La inicialización de la base de datos ahora se gestiona desde src/core/config.py 
# a través de la función init_resources().

def init_db():
    from src.core.config import init_resources
    init_resources()
