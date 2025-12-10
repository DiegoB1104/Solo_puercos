from src.database.connection import get_db_connection

class DashboardController:
    """Controlador para estadísticas del Dashboard."""

    def get_total_sales_month(self):
        """Retorna el total de ventas del mes actual."""
        query = """
            SELECT SUM(total) as total 
            FROM ventas 
            WHERE strftime('%Y-%m', fecha_venta) = strftime('%Y-%m', 'now')
        """
        with get_db_connection() as conn:
            cursor = conn.cursor()
            result = cursor.execute(query).fetchone()
            return result['total'] if result['total'] else 0.0

    def get_total_profit_month(self):
        """
        Calcula la utilidad del mes.
        Utilidad = Venta Total - Costo Proporcional del producto vendido.
        Costo Proporcional = Peso Vendido * Costo por Kg del Lote
        """
        query = """
            SELECT 
                SUM(v.total - (v.peso_vendido * l.costo_por_kg)) as utilidad
            FROM ventas v
            JOIN lotes l ON v.lote_id = l.id
            WHERE strftime('%Y-%m', v.fecha_venta) = strftime('%Y-%m', 'now')
        """
        with get_db_connection() as conn:
            cursor = conn.cursor()
            result = cursor.execute(query).fetchone()
            return result['utilidad'] if result['utilidad'] else 0.0

    def get_sales_by_day(self):
        """Retorna ventas agrupadas por día del mes actual."""
        query = """
            SELECT strftime('%Y-%m-%d', fecha_venta) as dia, SUM(total) as total
            FROM ventas
            WHERE strftime('%Y-%m', fecha_venta) = strftime('%Y-%m', 'now')
            GROUP BY dia
            ORDER BY dia ASC
        """
        with get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query).fetchall()
            return {row['dia']: row['total'] for row in rows}

    def get_top_products(self):
        """Retorna ventas por tipo de producto."""
        query = """
            SELECT tipo_producto, SUM(total) as total
            FROM ventas
            WHERE strftime('%Y-%m', fecha_venta) = strftime('%Y-%m', 'now')
            GROUP BY tipo_producto
            ORDER BY total DESC
        """
        with get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query).fetchall()
            return {row['tipo_producto']: row['total'] for row in rows}
            
    def get_sales_by_month(self):
        """Retorna ventas agrupadas por mes del año actual."""
        query = """
            SELECT strftime('%Y-%m', fecha_venta) as mes, SUM(total) as total
            FROM ventas
            WHERE strftime('%Y', fecha_venta) = strftime('%Y', 'now')
            GROUP BY mes
            ORDER BY mes ASC
        """
        with get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query).fetchall()
            return {row['mes']: row['total'] for row in rows}
            
    def get_top_clients(self):
        """Retorna los 5 mejores clientes del mes."""
        query = """
            SELECT nombre_cliente_directo, SUM(total) as total
            FROM ventas
            WHERE strftime('%Y-%m', fecha_venta) = strftime('%Y-%m', 'now')
            GROUP BY nombre_cliente_directo
            ORDER BY total DESC
            LIMIT 5
        """
        with get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query).fetchall()
            return {row['nombre_cliente_directo']: row['total'] for row in rows}
            
    def get_detailed_month_sales(self):
        """
        Retorna lista de ventas del mes actual, agrupadar por factura.
        [Fecha, Cliente, Items (Resumen), Total]
        """
        query = """
            SELECT 
                f.fecha,
                f.numero as factura,
                v.nombre_cliente_directo as cliente_nombre,
                v.tipo_producto,
                v.peso_vendido,
                v.total as subtotal
            FROM ventas v
            JOIN facturas f ON f.numero = v.numero_factura
            WHERE strftime('%Y-%m', f.fecha) = strftime('%Y-%m', 'now')
            ORDER BY f.fecha DESC
        """
        with get_db_connection() as conn:
            cursor = conn.cursor()
            rows = cursor.execute(query).fetchall()
            
            # Group by invoice
            grouped = {}
            for row in rows:
                inv_num = row['factura']
                if inv_num not in grouped:
                    grouped[inv_num] = {
                        'fecha_venta': row['fecha'],
                        'nombre_cliente_directo': row['cliente_nombre'],
                        'items': [],
                        'total': 0.0
                    }
                
                # Add item detail
                item_desc = f"{row['tipo_producto']} ({row['peso_vendido']} lb)"
                grouped[inv_num]['items'].append(item_desc)
                grouped[inv_num]['total'] += row['subtotal']
                
            # Convert to list
            result = []
            for inv_num, data in grouped.items():
                data['item_detail'] = ", ".join(data['items'])
                result.append(data)
                
            return result
