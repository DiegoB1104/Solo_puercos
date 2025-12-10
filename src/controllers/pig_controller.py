from src.database.connection import get_db_connection
from src.models.pig import Pig

class PigController:
    def get_pigs_by_lote(self, lote_id):
        """Retorna todos los cerdos de un lote."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM cerdos WHERE lote_id = ?", (lote_id,))
            return [Pig.from_row(row) for row in cursor.fetchall()]

    def sacrifice_pigs(self, pig_ids):
        """
        Marca cerdos como SACRIFICADO.
        Retorna la cantidad de cerdos actualizados.
        """
        if not pig_ids:
            return 0
            
        with get_db_connection() as conn:
            cursor = conn.cursor()
            # Generate placeholders for IN clause
            placeholders = ','.join('?' * len(pig_ids))
            query = f"UPDATE cerdos SET estado = 'SACRIFICADO' WHERE id IN ({placeholders})"
            cursor.execute(query, tuple(pig_ids))
            return cursor.rowcount

    def get_total_sacrifice_weight(self):
        """Retorna el peso total de todos los cerdos SACRIFICADOS (para inventario global)."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT SUM(peso) FROM cerdos WHERE estado = 'SACRIFICADO'")
            result = cursor.fetchone()[0]
            return result if result else 0.0
