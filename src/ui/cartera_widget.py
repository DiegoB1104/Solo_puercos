from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                               QTableWidgetItem, QPushButton, QLabel, QHeaderView, 
                               QMessageBox, QDialog, QDoubleSpinBox, QFormLayout, QDialogButtonBox)
from PySide6.QtCore import Qt
from src.controllers.debt_controller import DebtController
from src.services.formatters import format_currency_co

class PaymentDialog(QDialog):
    def __init__(self, debt_amount, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Registrar Abono")
        self.layout = QFormLayout(self)
        
        self.lbl_debt = QLabel(format_currency_co(debt_amount))
        self.input_amount = QDoubleSpinBox()
        self.input_amount.setMaximum(debt_amount)
        self.input_amount.setPrefix("$ ")
        
        self.layout.addRow("Deuda Pendiente:", self.lbl_debt)
        self.layout.addRow("Monto Abono:", self.input_amount)
        
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.layout.addRow(self.buttons)
        
    def get_amount(self):
        return self.input_amount.value()

class CarteraWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.controller = DebtController()
        self.init_ui()
        self.refresh_data()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Header
        header = QHBoxLayout()
        header.addWidget(QLabel("GESTIÓN DE CARTERA (CUENTAS POR COBRAR)"))
        header.addStretch()
        btn_refresh = QPushButton("Actualizar")
        btn_refresh.clicked.connect(self.refresh_data)
        header.addWidget(btn_refresh)
        layout.addLayout(header)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID Venta", "Cliente", "Fecha", "Total", "Deuda", "Acción"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        layout.addWidget(self.table)
        
    def refresh_data(self):
        sales = self.controller.get_pending_sales()
        self.table.setRowCount(0)
        
        for row, sale in enumerate(sales):
            self.table.insertRow(row)
            
            client_name = sale.nombre_cliente_directo or "Anónimo"
            
            self.table.setItem(row, 0, QTableWidgetItem(str(sale.id)))
            self.table.setItem(row, 1, QTableWidgetItem(client_name))
            self.table.setItem(row, 2, QTableWidgetItem(str(sale.fecha_venta)))
            self.table.setItem(row, 3, QTableWidgetItem(format_currency_co(sale.total)))
            self.table.setItem(row, 4, QTableWidgetItem(format_currency_co(sale.monto_pendiente)))
            
            # Action Button
            btn_pay = QPushButton("Abonar")
            btn_pay.clicked.connect(lambda checked=False, s=sale: self.make_payment(s))
            self.table.setCellWidget(row, 5, btn_pay)
            
    def make_payment(self, sale):
        dialog = PaymentDialog(sale.monto_pendiente, self)
        if dialog.exec():
            amount = dialog.get_amount()
            if amount > 0:
                try:
                    new_status = self.controller.add_payment(sale.id, amount)
                    msg = "Pago registrado."
                    if new_status == "PAGADO":
                        msg += " La deuda ha sido saldada."
                    QMessageBox.information(self, "Éxito", msg)
                    self.refresh_data()
                except Exception as e:
                     QMessageBox.warning(self, "Error", str(e))
            else:
                QMessageBox.warning(self, "Error", "El monto debe ser mayor a 0")
