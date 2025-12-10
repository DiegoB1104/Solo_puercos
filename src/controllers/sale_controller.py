from datetime import datetime
from src.database.connection import get_db_connection
from src.models.sale import Venta
from src.models.invoice import Factura
from src.controllers.batch_controller import BatchController
from src.services.pdf_generator import PDFGenerator
from src.models.client import Cliente
from src.controllers.client_controller import ClientController

class SaleController:
    """Controlador para la gestión de ventas."""
    
    def __init__(self):
        self.batch_controller = BatchController()
        self.client_controller = ClientController()
        self.pdf_generator = PDFGenerator()

    def registrar_venta_multi(self, items, cliente=None, nombre_cliente_manual=None, monto_pagado_total=None):
        """
        Registra una venta con múltiples productos.
        monto_pagado_total: Cuánto pagó el cliente del total.
        """
        numero_factura = self._generate_invoice_number()
        
        # Lógica de Cliente Manual -> Cliente Real
        if not cliente and nombre_cliente_manual:
            # Buscar si ya existe (opcional) o crear uno nuevo directo
            # Por simplicidad y requerimiento "omitir telefono", creamos uno nuevo
            # pero mejor buscamos primero para no duplicar si escriben el mismo nombre
            existing = self.client_controller.search_clients(nombre_cliente_manual)
            matching = [c for c in existing if c.nombre.lower() == nombre_cliente_manual.lower()]
            
            if matching:
                cliente = matching[0]
            else:
                new_id = self.client_controller.create_client(nombre_cliente_manual, "")
                cliente = Cliente(id=new_id, nombre=nombre_cliente_manual, telefono="")
                
        cliente_id = cliente.id if cliente else None
        nombre_final = cliente.nombre if cliente else "Anónimo"
        fecha_actual = datetime.now()
        
        # Calcular Totales y Lógica de Deuda
        grand_total = sum(item['peso'] * item['precio'] for item in items)
        
        if monto_pagado_total is None:
            monto_pagado_total = grand_total # Asumimos pago completo si no se especifica
            
        monto_pendiente_total = grand_total - monto_pagado_total
        es_credito = monto_pendiente_total > 0.01
        
        ventas_creadas = []
        # Distribuir el pago proporcionalmente o asignarlo al primer item?
        # Estrategia simple: Marcar cada sub-venta con el mismo estado global 
        # (Esto es una simplificación, idealmente una factura agrupa ventas, pero aquí venta=item)
        # O mejor: Creamos un registro de venta por item. La deuda se trackea por item? 
        # El requerimiento dice "pagos y fiados".
        # Si hay varios items, distribuir el pago es complejo.
        # Vamos a distribuir el 'monto_pagado' proporcionalmente al peso/valor de cada item para mantener consistencia.
        
        remaining_payment = monto_pagado_total
        
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # 2. Procesar Items
            for i, item in enumerate(items):
                subtotal = item['peso'] * item['precio']
                
                # Proporción del pago para este item
                if grand_total > 0:
                    ratio = subtotal / grand_total
                    pago_asignado = monto_pagado_total * ratio
                else:
                    pago_asignado = 0
                
                pendiente_asignado = subtotal - pago_asignado
                estado_pago = "PENDIENTE" if pendiente_asignado > 0.01 else "PAGADO"
                
                venta = Venta(
                    id=None,
                    tipo_producto=item['tipo'],
                    peso_vendido=item['peso'],
                    precio_por_kg=item['precio'],
                    total=subtotal,
                    cliente_id=cliente_id,
                    nombre_cliente_directo=nombre_final,
                    numero_factura=numero_factura,
                    fecha_venta=fecha_actual,
                    estado_pago=estado_pago,
                    monto_pagado=pago_asignado,
                    monto_pendiente=pendiente_asignado
                )
                
                # Insert Venta
                cursor.execute("""
                    INSERT INTO ventas (tipo_producto, peso_vendido, precio_por_kg, total,
                                          cliente_id, nombre_cliente_directo, numero_factura, fecha_venta,
                                          estado_pago, monto_pagado, monto_pendiente)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (venta.tipo_producto, venta.peso_vendido, venta.precio_por_kg, venta.total,
                      venta.cliente_id, venta.nombre_cliente_directo, venta.numero_factura, venta.fecha_venta,
                      venta.estado_pago, venta.monto_pagado, venta.monto_pendiente))
                
                venta.id = cursor.lastrowid
                ventas_creadas.append(venta)
            
            # 3. Generar PDF
            try:
                # Nota: Pasamos None como 'lote' porque ya no existe asociación directa 1:1 en la venta
                # Podríamos pasar un objeto dummy o modificar generar_factura para que no use lote.proveedor
                pdf_path = self.pdf_generator.generar_factura(ventas_creadas, cliente, numero_factura)
            except Exception as e:
                raise Exception(f"Error generando PDF: {e}")
            
            # 4. Insertar Factura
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
