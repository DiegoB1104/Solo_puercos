from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QComboBox, QLineEdit, QPushButton, QFormLayout, 
                               QGroupBox, QMessageBox, QCheckBox, QScrollArea)
from PySide6.QtCore import Qt
from src.controllers.sale_controller import SaleController
from src.controllers.client_controller import ClientController
from src.controllers.batch_controller import BatchController
from src.services.formatters import format_currency_co, format_weight_co

class ProductRow(QWidget):
    """Fila para un producto individual (Checkbox + Inputs)."""
    def __init__(self, product_name, parent_callback):
        super().__init__()
        self.product_name = product_name
        self.callback = parent_callback # callback to recalc total
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 5, 0, 5)
        
        # Checkbox
        self.chk_active = QCheckBox(product_name)
        self.chk_active.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.chk_active.toggled.connect(self.on_toggle)
        
        # Inputs (Hidden initially)
        self.input_weight = QLineEdit()
        self.input_weight.setPlaceholderText("Peso (lb)")
        self.input_weight.setFixedWidth(120)
        self.input_weight.textChanged.connect(self.callback)
        
        self.input_price = QLineEdit()
        self.input_price.setPlaceholderText("Precio/Lb ($)")
        self.input_price.setFixedWidth(120)
        self.input_price.textChanged.connect(self.callback)
        
        layout.addWidget(self.chk_active)
        layout.addStretch()
        layout.addWidget(self.input_weight)
        layout.addWidget(self.input_price)
        
        # Initial State
        self.input_weight.setVisible(False)
        self.input_price.setVisible(False)

    def on_toggle(self, checked):
        self.input_weight.setVisible(checked)
        self.input_price.setVisible(checked)
        if not checked:
            self.input_weight.clear()
            self.input_price.clear()
        self.callback() # Recalc total

    def get_data(self):
        """Retorna (peso, precio) si está activo, None si no."""
        if not self.chk_active.isChecked():
            return None
            
        def parse(txt):
            try:
                clean = txt.replace('.', '').replace(',', '.')
                return float(clean)
            except:
                return 0.0
                
        w = parse(self.input_weight.text())
        p = parse(self.input_price.text())
        return {'tipo': self.product_name, 'peso': w, 'precio': p}

class SalesWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.sale_controller = SaleController()
        self.client_controller = ClientController()
        self.batch_controller = BatchController()
        
        self.selected_client = None
        self.product_rows = []
        
        self.init_ui()
        self.refresh_data()

    def init_ui(self):
        layout = QHBoxLayout(self)
        
        # --- COLUMNA IZQUIERDA: Formulario ---
        form_container = QWidget()
        form_layout = QVBoxLayout(form_container)
        
        # Grupo: Selección de Lote (Eliminado/Reemplazado)
        # gb_batch = QGroupBox("1. Inventario Disponible") - ELIMINADO POR PETICION USUARIO
        # form_layout.addWidget(gb_batch)
        
        # Grupo: Cliente
        gb_client = QGroupBox("1. Datos del Cliente")
        client_layout = QFormLayout()
        
        self.input_client_search = QLineEdit()
        self.input_client_search.setPlaceholderText("Buscar cliente registrado...")
        self.input_client_search.textChanged.connect(self.search_client_live)
        
        self.cb_clients = QComboBox()
        self.cb_clients.currentIndexChanged.connect(self.on_client_selected)
        
        self.input_client_manual = QLineEdit()
        self.input_client_manual.setPlaceholderText("O escribir nombre directo...")
        self.input_client_manual.textChanged.connect(self.on_manual_client_change)
        
        client_layout.addRow("Buscar:", self.input_client_search)
        client_layout.addRow("Seleccionar:", self.cb_clients)
        client_layout.addRow("Manual:", self.input_client_manual)
        gb_client.setLayout(client_layout)
        form_layout.addWidget(gb_client)
        
        # Grupo: Selección de Productos (Dinámico)
        gb_products = QGroupBox("2. Selección de Productos")
        prod_layout = QVBoxLayout()
        
        self.products = ["CERDO", "HUESO", "COSTILLA", "TOCINO"]
        for p_name in self.products:
            row = ProductRow(p_name, self.calculate_total)
            prod_layout.addWidget(row)
            self.product_rows.append(row)
            
        gb_products.setLayout(prod_layout)
        form_layout.addWidget(gb_products)
        
        # Total
        self.lbl_total = QLabel("$ 0,00")
        self.lbl_total.setStyleSheet("font-size: 24px; font-weight: bold; color: #D32F2F;")
        self.lbl_total.setAlignment(Qt.AlignCenter)
        form_layout.addWidget(self.lbl_total)
        
        # Payment Inputs (Pago vs Fiado)
        gb_payment = QGroupBox("3. Pago")
        pay_layout = QFormLayout()
        
        self.input_payment = QLineEdit()
        self.input_payment.setPlaceholderText("Monto a Pagar ($)")
        self.input_payment.textChanged.connect(self.calculate_debt)
        
        self.lbl_debt = QLabel("$ 0,00") # Fiado
        self.lbl_debt.setStyleSheet("color: red; font-weight: bold;")
        
        pay_layout.addRow("Abono Inicial:", self.input_payment)
        pay_layout.addRow("Fiado (Cartera):", self.lbl_debt)
        gb_payment.setLayout(pay_layout)
        form_layout.addWidget(gb_payment)
        
        # Botón
        self.btn_sell = QPushButton("REGISTRAR VENTA")
        self.btn_sell.setFixedHeight(50)
        self.btn_sell.clicked.connect(self.process_sale)
        form_layout.addWidget(self.btn_sell)
        
        form_layout.addStretch()
        
        # --- COLUMNA DERECHA: Info ---
        info_container = QWidget()
        info_layout = QVBoxLayout(info_container)
        info_layout.addWidget(QLabel("Nota: Si queda saldo pendiente, se enviará a Cartera."))
        info_layout.addStretch()
        
        layout.addWidget(form_container, 2)
        layout.addWidget(info_container, 1)

    def refresh_data(self):
        # Update global inventory - ELIMINADO
        # meat = self.sale_controller.get_global_inventory()
        # self.lbl_inventory.setText(f"{format_weight_co(meat)}")
        
        self.load_clients()
        
    def load_clients(self, term=""):
        if term:
            clients = self.client_controller.search_clients(term)
        else:
            clients = self.client_controller.get_all_clients()
        self.cb_clients.blockSignals(True)
        self.cb_clients.clear()
        self.cb_clients.addItem("--- Seleccionar Cliente ---", None)
        for client in clients:
            self.cb_clients.addItem(client.nombre, client)
        self.cb_clients.blockSignals(False)

    def search_client_live(self, text):
        self.load_clients(text)

            
    def on_client_selected(self):
        idx = self.cb_clients.currentIndex()
        if idx > 0:
            self.selected_client = self.cb_clients.itemData(idx)
            self.input_client_manual.clear()
        else:
            self.selected_client = None

    def on_manual_client_change(self, text):
        if text:
            self.cb_clients.setCurrentIndex(0)
            self.selected_client = None

    def calculate_total(self):
        total = 0.0
        for row in self.product_rows:
            data = row.get_data()
            if data:
                total += data['peso'] * data['precio']
        self.lbl_total.setText(format_currency_co(total))
        self.calculate_debt() # Recalc debt when total changes

    def calculate_debt(self):
        try:
            total_str = self.lbl_total.text().replace('.', '').replace(',', '.').replace('$ ', '')
            total = float(total_str)
        except:
            total = 0.0
            
        try:
            payment_txt = self.input_payment.text().replace('.', '').replace(',', '.')
            payment = float(payment_txt)
        except:
            payment = 0.0
            
        debt = total - payment
        if debt < 0: debt = 0.0
        self.lbl_debt.setText(format_currency_co(debt))

    def process_sale(self):
        # Lote id not needed anymore
        # lote_id = self.cb_lotes.currentData()
            
        items = []
        for row in self.product_rows:
            data = row.get_data()
            if data:
                if data['peso'] <= 0 or data['precio'] <= 0:
                    QMessageBox.warning(self, "Error", f"Peso y Precio deben ser mayores a 0 para {data['tipo']}")
                    return
                items.append(data)
                
        if not items:
            QMessageBox.warning(self, "Error", "Seleccione al menos un producto")
            return
            
        manual_name = self.input_client_manual.text()
        if not self.selected_client and not manual_name:
            QMessageBox.warning(self, "Error", "Debe seleccionar un cliente o escribir un nombre")
            return
            
        # Validate Payment
        try:
            payment_txt = self.input_payment.text().replace('.', '').replace(',', '.')
            payment = float(payment_txt) if payment_txt else 0.0
        except:
             QMessageBox.warning(self, "Error", "Monto de pago inválido")
             return
             
        # Calculate Total again to be sure
        grand_total = sum(i['peso'] * i['precio'] for i in items)
        
        if payment > grand_total:
             QMessageBox.warning(self, "Error", "El abono no puede ser mayor al total")
             return

        try:
            pdf_path = self.sale_controller.registrar_venta_multi(
                items=items,
                cliente=self.selected_client,
                nombre_cliente_manual=manual_name,
                monto_pagado_total=payment
            )
            QMessageBox.information(self, "Éxito", f"Venta registrada!\nFactura generada en:\n{pdf_path}")
            
            # Reset form
            for row in self.product_rows:
                row.chk_active.setChecked(False)
            self.input_client_manual.clear()
            self.cb_clients.setCurrentIndex(0)
            self.input_payment.clear()
            self.refresh_data()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
