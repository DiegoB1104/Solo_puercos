from src.database.connection import get_db_connection
from src.models.client import Cliente

class ClientController:
    """Controlador para la gestión de clientes."""

    def create_client(self, nombre, telefono, direccion):
        """Crea un nuevo cliente en la base de datos."""
        query = "INSERT INTO clientes (nombre, telefono, direccion) VALUES (?, ?, ?)"
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (nombre, telefono, direccion))
            return cursor.lastrowid

    def get_all_clients(self):
        """Obtiene todos los clientes."""
        query = "SELECT * FROM clientes ORDER BY nombre ASC"
        with get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query).fetchall()
            return [Cliente.from_row(row) for row in rows]
            
    def search_clients(self, term):
        """Busca clientes por nombre."""
        query = "SELECT * FROM clientes WHERE nombre LIKE ? ORDER BY nombre ASC"
        with get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, (f"%{term}%",)).fetchall()
            return [Cliente.from_row(row) for row in rows]

    def update_client(self, client_id, nombre, telefono, direccion):
        """Actualiza la información de un cliente."""
        query = "UPDATE clientes SET nombre = ?, telefono = ?, direccion = ? WHERE id = ?"
        with get_db_connection() as conn:
            conn.execute(query, (nombre, telefono, direccion, client_id))

    def delete_client(self, client_id):
        """Elimina un cliente."""
        query = "DELETE FROM clientes WHERE id = ?"
        with get_db_connection() as conn:
            conn.execute(query, (client_id,))
