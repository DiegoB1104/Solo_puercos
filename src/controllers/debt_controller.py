from src.database.connection import get_db_connection
from src.models.sale import Venta
from src.models.payment import Pago
from datetime import datetime

class DebtController:
    """Controlador para la gestión de cartera (deudas)."""
    
    def get_pending_sales(self):
        """Retorna todas las ventas con estado PENDIENTE."""
        query = """
        SELECT * FROM ventas WHERE estado_pago = 'PENDIENTE' ORDER BY fecha_venta DESC
        """
        with get_db_connection() as conn:
            conn.row_factory =  lambda c, r: dict(zip([col[0] for col in c.description], r))
            cursor = conn.cursor()
            rows = cursor.execute(query).fetchall()
            return [Venta.from_row(row) for row in rows]
            
    def get_payments_by_sale(self, venta_id):
        """Retorna el historial de pagos de una venta."""
        query = """
        SELECT * FROM pagos WHERE venta_id = ? ORDER BY fecha DESC
        """
        with get_db_connection() as conn:
            conn.row_factory = lambda c, r: dict(zip([col[0] for col in c.description], r))
            cursor = conn.cursor()
            rows = cursor.execute(query, (venta_id,)).fetchall()
            return [Pago.from_row(row) for row in rows]

    def add_payment(self, venta_id, amount):
        """Registra un abono a una venta."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # 1. Obtener venta actual
            cursor.execute("SELECT total, monto_pagado FROM ventas WHERE id = ?", (venta_id,))
            row = cursor.fetchone()
            if not row:
                raise ValueError("Venta no encontrada")
                
            total, current_paid = row
            new_paid = current_paid + amount
            new_pending = total - new_paid
            
            if new_pending < -0.01: # Tolerancia pequeña
                 raise ValueError("El abono supera la deuda pendiente")
            
            # 2. Insertar Pago
            cursor.execute("INSERT INTO pagos (venta_id, monto) VALUES (?, ?)", (venta_id, amount))
            
            # 3. Actualizar Venta
            new_status = "PAGADO" if new_pending <= 0.01 else "PENDIENTE"
            if new_pending < 0: new_pending = 0
            
            cursor.execute("""
                UPDATE ventas 
                SET monto_pagado = ?, monto_pendiente = ?, estado_pago = ?
                WHERE id = ?
            """, (new_paid, new_pending, new_status, venta_id))
            
            return new_status
