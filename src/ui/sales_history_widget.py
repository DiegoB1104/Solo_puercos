from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QTableWidget, QTableWidgetItem, QHeaderView, QComboBox, QPushButton)
from PySide6.QtCore import Qt
from src.controllers.sale_controller import SaleController
from src.services.formatters import format_currency_co
from datetime import datetime

class SalesHistoryWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.controller = SaleController()
        
        self.init_ui()
        self.load_history()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # --- Filters ---
        filter_layout = QHBoxLayout()
        
        self.cb_month = QComboBox()
        months = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", 
                  "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        self.cb_month.addItems(months)
        self.cb_month.setCurrentIndex(datetime.now().month - 1)
        
        self.cb_day = QComboBox()
        self.cb_day.addItem("Todos los días", None)
        for d in range(1, 32):
            self.cb_day.addItem(str(d), d)
        
        self.cb_year = QComboBox()
        current_year = datetime.now().year
        for y in range(current_year, current_year - 5, -1):
            self.cb_year.addItem(str(y))
            
        btn_refresh = QPushButton("Filtrar / Actualizar")
        btn_refresh.clicked.connect(self.load_history)
        
        filter_layout.addWidget(QLabel("Año:"))
        filter_layout.addWidget(self.cb_year)
        filter_layout.addWidget(QLabel("Mes:"))
        filter_layout.addWidget(self.cb_month)
        filter_layout.addWidget(QLabel("Día:"))
        filter_layout.addWidget(self.cb_day)
        filter_layout.addWidget(btn_refresh)
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # --- Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Fecha", "Factura", "Cliente", "Productos (Detalle)", "Total"])
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch) # Product Detail stretches
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
    def load_history(self):
        month_idx = self.cb_month.currentIndex() + 1
        year_str = self.cb_year.currentText()
        day_val = self.cb_day.currentData()
        
        data = self.controller.get_sales_history(month=month_idx, year=int(year_str), day=day_val)
        
        self.table.setRowCount(0)
        for row, item in enumerate(data):
            self.table.insertRow(row)
            
            # Format date friendly
            try:
                date_str_clean = item['fecha'].split('.')[0]
                date_obj = datetime.strptime(date_str_clean, '%Y-%m-%d %H:%M:%S')
                date_str = date_obj.strftime('%d/%m/%Y %H:%M')
            except ValueError:
                date_str = item['fecha'] # Fallback
            
            self.table.setItem(row, 0, QTableWidgetItem(date_str))
            self.table.setItem(row, 1, QTableWidgetItem(item['factura']))
            self.table.setItem(row, 2, QTableWidgetItem(item['cliente'] or "Anónimo"))
            self.table.setItem(row, 3, QTableWidgetItem(item['items_str']))
            self.table.setItem(row, 4, QTableWidgetItem(format_currency_co(item['total'])))

    def showEvent(self, event):
        """Auto refresh when tab is selected"""
        self.load_history()
        super().showEvent(event)
