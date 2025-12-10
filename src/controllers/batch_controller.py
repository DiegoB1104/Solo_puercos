from src.database.connection import get_db_connection
from src.models.batch import Lote

class BatchController:
    """Controlador para la gestión de lotes (Inventario)."""

    def create_batch(self, proveedor, peso_total, costo_total, pig_weights):
        """
        Registra un nuevo lote de cerdos.
        pig_weights: Lista de floats con los pesos individuales.
        """
        lote = Lote(
            id=None,
            proveedor=proveedor,
            peso_total=peso_total,
            peso_disponible=peso_total, # Inicialmente igual al total
            cantidad_cerdos=len(pig_weights),
            costo_total=costo_total,
            costo_por_kg=0.0
        )
        lote.calcular_costo_por_kg() # Lógica de negocio
        
        query_lote = """
        INSERT INTO lotes (proveedor, peso_total, peso_disponible, cantidad_cerdos, costo_total, costo_por_kg, estado)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        query_pig = "INSERT INTO cerdos (lote_id, peso, estado) VALUES (?, ?, 'VIVO')"
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query_lote, (
                lote.proveedor,
                lote.peso_total,
                lote.peso_disponible,
                lote.cantidad_cerdos,
                lote.costo_total,
                lote.costo_por_kg,
                lote.estado
            ))
            lote_id = cursor.lastrowid
            
            # Insertar cerdos individuales
            pig_data = [(lote_id, w) for w in pig_weights]
            cursor.executemany(query_pig, pig_data)
            
            return lote_id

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
