from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                               QTableWidgetItem, QPushButton, QLineEdit, QLabel, 
                               QHeaderView, QMessageBox, QDialog, QFormLayout, QDialogButtonBox, QDoubleSpinBox)
from PySide6.QtCore import Qt
from src.controllers.batch_controller import BatchController
from src.services.formatters import format_currency_co, format_weight_co

class BatchFormDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nuevo Lote")
        self.layout = QFormLayout(self)
        
        self.proveedor_input = QLineEdit()
        self.peso_input = QDoubleSpinBox()
        self.peso_input.setMaximum(10000.0)
        self.peso_input.setSuffix(" lb")
        
        self.costo_input = QDoubleSpinBox()
        self.costo_input.setMaximum(100000000.0)
        self.costo_input.setPrefix("$ ")
        
        self.layout.addRow("Proveedor:", self.proveedor_input)
        self.layout.addRow("Peso Total:", self.peso_input)
        self.layout.addRow("Costo Total:", self.costo_input)
        
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.layout.addRow(self.buttons)

    def get_data(self):
        return {
            "proveedor": self.proveedor_input.text(),
            "peso_total": self.peso_input.value(),
            "costo_total": self.costo_input.value()
        }

class BatchesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.controller = BatchController()
        self.init_ui()
        self.refresh_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Toolbar
        toolbar = QHBoxLayout()
        btn_add = QPushButton("Registrar Nuevo Lote")
        btn_add.clicked.connect(self.add_batch)
        toolbar.addWidget(btn_add)
        toolbar.addStretch()
        layout.addLayout(toolbar)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Proveedor", "Peso Total", "Disponible", "Costo Total", "Costo/Kg", "Estado"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        layout.addWidget(self.table)

    def refresh_data(self):
        batches = self.controller.get_all_batches()
        self.populate_table(batches)

    def populate_table(self, batches):
        self.table.setRowCount(0)
        for row, batch in enumerate(batches):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(batch.id)))
            self.table.setItem(row, 1, QTableWidgetItem(batch.proveedor))
            self.table.setItem(row, 2, QTableWidgetItem(format_weight_co(batch.peso_total)))
            self.table.setItem(row, 3, QTableWidgetItem(format_weight_co(batch.peso_disponible)))
            self.table.setItem(row, 4, QTableWidgetItem(format_currency_co(batch.costo_total)))
            self.table.setItem(row, 5, QTableWidgetItem(format_currency_co(batch.costo_por_kg)))
            self.table.setItem(row, 6, QTableWidgetItem(batch.estado))
            
            # Color row logic if needed (e.g., AGOTADO in red)

    def add_batch(self):
        dialog = BatchFormDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            if data["proveedor"] and data["peso_total"] > 0:
                self.controller.create_batch(**data)
                self.refresh_data()
            else:
                QMessageBox.warning(self, "Error", "Datos inválidos (Proveedor requerido, Peso > 0)")
