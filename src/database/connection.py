import sqlite3
import os
from contextlib import contextmanager

DB_NAME = "puercos_benavides.db"

def get_db_path():
    """Retorna la ruta absoluta a la base de datos."""
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base_dir, DB_NAME)

@contextmanager
def get_db_connection():
    """Generador de contexto para obtener conexión a la base de datos."""
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row  # Permite acceder a columnas por nombre
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
