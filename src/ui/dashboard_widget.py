from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
                               QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy)
from PySide6.QtCore import QTimer, Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

from src.controllers.dashboard_controller import DashboardController
from src.services.formatters import format_currency_co

class StatCard(QFrame):
    def __init__(self, title, value, parent=None):
        super().__init__(parent)
        self.setObjectName("StatCard")
        layout = QVBoxLayout(self)
        
        lbl_title = QLabel(title)
        lbl_title.setObjectName("StatTitle")
        
        self.lbl_value = QLabel(value)
        self.lbl_value.setObjectName("StatValue")
        self.lbl_value.setAlignment(Qt.AlignRight)
        
        layout.addWidget(lbl_title)
        layout.addWidget(self.lbl_value)

    def update_value(self, value):
        self.lbl_value.setText(value)

class SimpleBarChart(FigureCanvas):
    def __init__(self, title, color='#D32F2F', parent=None):
        self.fig = Figure(figsize=(5, 4), dpi=100)
        super().__init__(self.fig)
        self.setParent(parent)
        self.ax = self.fig.add_subplot(111)
        self.fig.patch.set_facecolor('#ffffff') # Match theme
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.color = color
        self.chart_title = title

    def update_chart(self, data_dict, x_label_func=None):
        self.ax.clear()
        
        keys = list(data_dict.keys())
        values = [data_dict[k] for k in keys]
        
        # Format Labels if function provided
        if x_label_func:
            labels = [x_label_func(k) for k in keys]
        else:
            labels = keys
            
        bars = self.ax.bar(labels, values, color=self.color, alpha=0.7)
        self.ax.set_title(self.chart_title, fontsize=10, fontweight='bold', color='#444')
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.grid(axis='y', linestyle='--', alpha=0.3)
        
        # Rotate labels if many items
        if len(labels) > 4:
           self.ax.tick_params(axis='x', rotation=30, labelsize=8)
           
        self.fig.tight_layout()
        self.draw()

class DashboardWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.controller = DashboardController()
        
        self.init_ui()
        
        # Timer Refresh (5 segundos)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_data)
        self.timer.start(5000)
        
        self.refresh_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # --- TARJETAS SUPERIORES ---
        cards_layout = QHBoxLayout()
        
        self.card_sales = StatCard("VENTAS DEL MES", "$ 0")
        self.card_top_prod = StatCard("PRODUCTO TOP", "-")
        
        cards_layout.addWidget(self.card_sales)
        cards_layout.addWidget(self.card_top_prod)
        
        layout.addLayout(cards_layout)
        
        # --- CHARTS AREA (Horizontal Layout) ---
        charts_container = QWidget()
        charts_layout = QHBoxLayout(charts_container)
        charts_layout.setContentsMargins(0, 10, 0, 10)
        
        # Chart 1: Top Clientes (Mantenemos Grafico)
        self.chart_clients = SimpleBarChart("Top 5 Clientes (Mes)", color="#1976D2")
        charts_layout.addWidget(self.chart_clients)
        
        # Tabla Top Productos (Ahora aquí)
        prod_container = QWidget()
        prod_layout = QVBoxLayout(prod_container)
        prod_layout.addWidget(QLabel("Productos Top"))
        self.table_products = QTableWidget()
        self.table_products.setColumnCount(2)
        self.table_products.setHorizontalHeaderLabels(["Producto", "Total"])
        self.table_products.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table_products.setAlternatingRowColors(True)
        prod_layout.addWidget(self.table_products)
        
        charts_layout.addWidget(prod_container)
        
        charts_container.setMinimumHeight(300)
        layout.addWidget(charts_container, 2)
        
        # --- TABLAS INFERIORES ---
        tables_layout = QHBoxLayout()
        
        # Tabla Ventas Diarias / Detalle (Ahora abajo)
        daily_container = QWidget()
        daily_layout = QVBoxLayout(daily_container)
        daily_layout.addWidget(QLabel("Detalle Ventas (Mes Actual)"))
        
        self.table_daily = QTableWidget()
        self.table_daily.setColumnCount(4)
        self.table_daily.setHorizontalHeaderLabels(["Fecha", "Cliente", "Detalle", "Total"])
        self.table_daily.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table_daily.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table_daily.setAlternatingRowColors(True)
        
        daily_layout.addWidget(self.table_daily)
        tables_layout.addWidget(daily_container)
        
        layout.addLayout(tables_layout, 1)

    def refresh_data(self):
        # 1. Total Ventas
        total_sales = self.controller.get_total_sales_month()
        self.card_sales.update_value(format_currency_co(total_sales))
        
        # 3. Top Productos (Data y Card)
        top_products = self.controller.get_top_products()
        if top_products:
            best_prod = list(top_products.keys())[0]
            self.card_top_prod.update_value(best_prod)
            # Update Table
            self.table_products.setRowCount(0)
            for row, (prod, total) in enumerate(top_products.items()):
                self.table_products.insertRow(row)
                self.table_products.setItem(row, 0, QTableWidgetItem(prod))
                self.table_products.setItem(row, 1, QTableWidgetItem(format_currency_co(total)))
        
        # 5. Charts Update (Solo Top Clientes)
        top_clients = self.controller.get_top_clients()
        self.chart_clients.update_chart(top_clients)
        
        # Ventas Detalladas (Tabla)
        # Fetch detailed list instead of aggregated day map
        sales_details = self.controller.get_detailed_month_sales()
        
        self.table_daily.setRowCount(0)
        for row, item in enumerate(sales_details):
            self.table_daily.insertRow(row)
            
            # Fecha (DD/MM/YYYY)
            try:
                date_str = item['fecha_venta'].split(' ')[0] # YYYY-MM-DD
            except:
                date_str = item['fecha_venta']
                
            cliente = item['nombre_cliente_directo'] or "Anónimo"
            # Detalle ya viene agrupado del controller
            detail = item['item_detail']
            total = item['total']
            
            self.table_daily.setItem(row, 0, QTableWidgetItem(date_str))
            self.table_daily.setItem(row, 1, QTableWidgetItem(cliente))
            self.table_daily.setItem(row, 2, QTableWidgetItem(detail))
            self.table_daily.setItem(row, 3, QTableWidgetItem(format_currency_co(total)))
