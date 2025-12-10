import sys
import os

# Add the project root to sys.path
sys.path.append(os.getcwd())

from src.database.connection import get_db_connection

def clear_db():
    # Order matters if there are foreign keys, but DELETE FROM doesn't check order usually unless constrained.
    # To be safe, delete child tables first: ventas (ref clientes, lotes), then others.
    tables = ['ventas', 'facturas', 'clientes', 'lotes', 'sqlite_sequence']
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Enable foreign key support to ensure we don't violate constraints if they were enforced (sqlite usually off by default but good practice)
        # But for clearing, we might want to just delete.
        # Let's just delete in safe order.
        
        for table in tables:
            try:
                cursor.execute(f"DELETE FROM {table}")
                print(f"Cleared table: {table}")
            except Exception as e:
                print(f"Error clearing table {table}: {e}")
        
    print("Database cleared successfully.")

if __name__ == "__main__":
    clear_db()
