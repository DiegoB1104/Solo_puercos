from datetime import datetime
from src.database.connection import get_db_connection
from src.models.sale import Venta
from src.models.invoice import Factura
from src.controllers.batch_controller import BatchController
from src.services.pdf_generator import PDFGenerator
from src.models.client import Cliente

class SaleController:
    """Controlador para la gestión de ventas."""
    
    def __init__(self):
        self.batch_controller = BatchController()
        self.pdf_generator = PDFGenerator()

    def registrar_venta_multi(self, lote_id, items, cliente=None, nombre_cliente_manual=None):
        """
        Registra una venta con múltiples productos.
        items: Lista de dicts [{'tipo': str, 'peso': float, 'precio': float}]
        """
        lote = self.batch_controller.get_batch_by_id(lote_id)
        if not lote:
            raise ValueError("Lote no encontrado.")
            
        # 1. Validar Peso Total Disponible
        total_weight_req = sum(item['peso'] for item in items)
        if lote.peso_disponible < total_weight_req:
             raise ValueError(f"Peso insuficiente. Req: {total_weight_req} lb vs Disp: {lote.peso_disponible} lb")

        numero_factura = self._generate_invoice_number()
        cliente_id = cliente.id if cliente else None
        nombre_final = cliente.nombre if cliente else nombre_cliente_manual
        fecha_actual = datetime.now()
        
        ventas_creadas = []
        grand_total = 0.0
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # 2. Procesar Items
            for item in items:
                subtotal = item['peso'] * item['precio']
                grand_total += subtotal
                
                venta = Venta(
                    id=None,
                    lote_id=lote_id,
                    tipo_producto=item['tipo'],
                    peso_vendido=item['peso'],
                    precio_por_kg=item['precio'],
                    total=subtotal,
                    cliente_id=cliente_id,
                    nombre_cliente_directo=nombre_final,
                    numero_factura=numero_factura,
                    fecha_venta=fecha_actual
                )
                
                # Insert Venta
                cursor.execute("""
                    INSERT INTO ventas (lote_id, tipo_producto, peso_vendido, precio_por_kg, total,
                                          cliente_id, nombre_cliente_directo, numero_factura, fecha_venta)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (venta.lote_id, venta.tipo_producto, venta.peso_vendido, venta.precio_por_kg, venta.total,
                      venta.cliente_id, venta.nombre_cliente_directo, venta.numero_factura, venta.fecha_venta))
                
                venta.id = cursor.lastrowid
                ventas_creadas.append(venta)
            
            # 3. Actualizar Inventario (Lote) UNA SOLA VEZ
            lote.actualizar_peso(total_weight_req)
            cursor.execute("""
                UPDATE lotes SET peso_disponible = ?, estado = ? WHERE id = ?
            """, (lote.peso_disponible, lote.estado, lote.id))
            
            # 4. Generar PDF
            try:
                pdf_path = self.pdf_generator.generar_factura(ventas_creadas, cliente, lote, numero_factura)
            except Exception as e:
                raise Exception(f"Error generando PDF: {e}")
            
            # 5. Insertar Factura (Sin venta_id individual, solo link por numero logicamente o implícito)
            # En nuestro nuevo schema no hay venta_id en Factura.
            cursor.execute("""
                INSERT INTO facturas (numero, fecha, total, pdf_path)
                VALUES (?, ?, ?, ?)
            """, (numero_factura, fecha_actual, grand_total, pdf_path))
            
            return pdf_path

    def _generate_invoice_number(self):
        """Genera un número de factura consecutivo."""
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM facturas")
            count = cursor.fetchone()[0]
            return f"PB-{count + 1:05d}"
            
    def get_sales_history(self, month=None, year=None, day=None):
        """
        Obtiene el historial de ventas agrupado por factura.
        """
        if not month: month = datetime.now().month
        if not year: year = datetime.now().year
        
        args = [f"{int(month):02d}", str(year)]
        query = """
            SELECT 
                f.fecha,
                f.numero as factura,
                v.nombre_cliente_directo as cliente,
                v.tipo_producto,
                v.peso_vendido,
                v.total as subtotal
            FROM ventas v
            JOIN facturas f ON f.numero = v.numero_factura
            WHERE strftime('%m', f.fecha) = ? AND strftime('%Y', f.fecha) = ?
        """
        
        if day:
            query += " AND strftime('%d', f.fecha) = ?"
            args.append(f"{int(day):02d}")
            
        query += " ORDER BY f.fecha DESC"
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query, tuple(args)).fetchall()
            
            # Agrupar por factura en memoria (más fácil que SQL complejo con group_concat)
            history = {}
            for row in rows:
                num = row['factura']
                if num not in history:
                    history[num] = {
                        'fecha': row['fecha'],
                        'factura': num,
                        'cliente': row['cliente'],
                        'items': [],
                        'total': 0.0
                    }
                
                # Agregar item summary
                item_str = f"{row['tipo_producto']} ({row['peso_vendido']} lb)"
                history[num]['items'].append(item_str)
                history[num]['total'] += row['subtotal']
            
            # Formatear salida
            result = []
            for num, data in history.items():
                data['items_str'] = ", ".join(data['items'])
                result.append(data)
                
            return result
