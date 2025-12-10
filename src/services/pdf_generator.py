import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from datetime import datetime
from src.services.formatters import format_currency_co, format_weight_co

class PDFGenerator:
    """Generador de facturas PDF usando ReportLab."""
    
    def __init__(self, output_dir="reports"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generar_factura(self, ventas, cliente, lote, numero_factura):
        """
        Genera un archivo PDF para la venta.
        ventas: Lista de objetos Venta
        """
        filename = f"factura_{numero_factura}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        c = canvas.Canvas(filepath, pagesize=letter)
        width, height = letter
        
        # --- Encabezado ---
        c.setFont("Helvetica-Bold", 18)
        c.drawString(1 * inch, height - 1 * inch, "PUERCOS BENAVIDES")
        
        c.setFont("Helvetica", 10)
        c.drawString(1 * inch, height - 1.2 * inch, "Venta de Carne de Cerdo de Alta Calidad")
        c.drawString(1 * inch, height - 1.35 * inch, f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        c.drawString(1 * inch, height - 1.5 * inch, f"Factura N°: {numero_factura}")
        
        # --- Datos del Cliente ---
        c.line(1 * inch, height - 1.7 * inch, 7.5 * inch, height - 1.7 * inch)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(1 * inch, height - 2 * inch, "Datos del Cliente")
        
        c.setFont("Helvetica", 10)
        # Asumimos que todos los items son para el mismo cliente (tomamos el primero)
        first_sale = ventas[0]
        cliente_nombre = cliente.nombre if cliente else first_sale.nombre_cliente_directo
        telefono = cliente.telefono if cliente else "N/A"
        direccion = cliente.direccion if cliente else "N/A"
        
        c.drawString(1 * inch, height - 2.25 * inch, f"Cliente: {cliente_nombre}")
        c.drawString(1 * inch, height - 2.4 * inch, f"Teléfono: {telefono}")
        c.drawString(1 * inch, height - 2.55 * inch, f"Dirección: {direccion}")
        
        # --- Detalles de la Venta (Tabla) ---
        c.line(1 * inch, height - 2.8 * inch, 7.5 * inch, height - 2.8 * inch)
        
        y_start = height - 3.2 * inch
        
        # Encabezados de tabla
        c.setFont("Helvetica-Bold", 10)
        c.drawString(1 * inch, y_start, "Producto")
        c.drawString(3 * inch, y_start, "Peso")
        c.drawString(5 * inch, y_start, "Precio/Lb")
        c.drawString(6.5 * inch, y_start, "Total")
        
        c.line(1 * inch, y_start - 5, 7.5 * inch, y_start - 5)
        
        # Datos (Loop)
        y_row = y_start - 20
        c.setFont("Helvetica", 10)
        
        total_factura = 0.0
        
        for venta in ventas:
            c.drawString(1 * inch, y_row, venta.tipo_producto.upper())
            c.drawString(3 * inch, y_row, format_weight_co(venta.peso_vendido))
            c.drawString(5 * inch, y_row, format_currency_co(venta.precio_por_kg))
            c.drawString(6.5 * inch, y_row, format_currency_co(venta.total))
            
            total_factura += venta.total
            y_row -= 15
        
        # --- Total ---
        c.line(1 * inch, y_row - 20, 7.5 * inch, y_row - 20)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(4.0 * inch, y_row - 45, "TOTAL A PAGAR:")
        c.drawString(6.5 * inch, y_row - 45, format_currency_co(total_factura))
        
        # --- Pie de página ---
        c.setFont("Helvetica-Oblique", 8)
        c.drawString(1 * inch, 1 * inch, "Gracias por su compra. Puercos Benavides.")
        
        c.save()
        return filepath
