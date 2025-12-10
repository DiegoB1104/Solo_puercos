from src.database.connection import get_db_connection
from src.models.batch import Lote

class BatchController:
    """Controlador para la gestión de lotes (Inventario)."""

    def create_batch(self, proveedor, peso_total, costo_total):
        """Registra un nuevo lote de cerdos."""
        lote = Lote(
            id=None,
            proveedor=proveedor,
            peso_total=peso_total,
            peso_disponible=peso_total, # Inicialmente igual al total
            costo_total=costo_total,
            costo_por_kg=0.0
        )
        lote.calcular_costo_por_kg() # Lógica de negocio
        
        query = """
        INSERT INTO lotes (proveedor, peso_total, peso_disponible, costo_total, costo_por_kg, estado)
        VALUES (?, ?, ?, ?, ?, ?)
        """
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (
                lote.proveedor,
                lote.peso_total,
                lote.peso_disponible,
                lote.costo_total,
                lote.costo_por_kg,
                lote.estado
            ))
            return cursor.lastrowid

    def get_active_batches(self):
        """Obtiene solo los lotes activos (con inventario)."""
        query = "SELECT * FROM lotes WHERE estado = 'ACTIVO' ORDER BY fecha_compra DESC"
        with get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query).fetchall()
            return [Lote.from_row(row) for row in rows]

    def get_all_batches(self):
        """Obtiene todos los lotes, historial completo."""
        query = "SELECT * FROM lotes ORDER BY fecha_compra DESC"
        with get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query).fetchall()
            return [Lote.from_row(row) for row in rows]
            
    def get_batch_by_id(self, batch_id):
        """Obtiene un lote específico."""
        query = "SELECT * FROM lotes WHERE id = ?"
        with get_db_connection() as conn:
            cursor = conn.cursor()
            row = cursor.execute(query, (batch_id,)).fetchone()
            if row:
                return Lote.from_row(row)
            return None
