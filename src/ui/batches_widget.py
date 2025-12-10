from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                               QTableWidgetItem, QPushButton, QLineEdit, QLabel, 
                               QHeaderView, QMessageBox, QDialog, QFormLayout, QDialogButtonBox, QDoubleSpinBox, QScrollArea, QCheckBox)
from PySide6.QtCore import Qt
from src.controllers.batch_controller import BatchController
from src.controllers.pig_controller import PigController
from src.services.formatters import format_currency_co, format_weight_co, format_weight_kg

class BatchFormDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nuevo Lote")
        self.resize(500, 400)
        self.layout = QVBoxLayout(self)
        
        # Form basic info
        form_layout = QFormLayout()
        self.proveedor_input = QLineEdit()
        self.costo_input = QDoubleSpinBox()
        self.costo_input.setMaximum(100000000.0)
        self.costo_input.setPrefix("$ ")
        
        form_layout.addRow("Proveedor:", self.proveedor_input)
        form_layout.addRow("Costo Total:", self.costo_input)
        self.layout.addLayout(form_layout)
        
        # Pig Entry
        self.layout.addWidget(QLabel("<b>Ingreso de Cerdos Individuales</b>"))
        
        control_layout = QHBoxLayout()
        self.spin_qty = QDoubleSpinBox() # Using Double to allow int but standard spinbox is fine. Let's use QSpinBox? NO, user said "un campo para ingresar cuantos cerdos tiene".
        # Actually standard QSpinBox is better for quantity.
        # But import was QDoubleSpinBox. I'll stick to logic or import QSpinBox.
        # It's cleaner to add QSpinBox to imports.
        # For now I will use what I have or request new imports.
        # I'll just use QDoubleSpinBox with decimals 0, or just add QSpinBox to imports in next step if needed.
        # Let's check imports. Main file has QDoubleSpinBox.
        
        control_layout.addWidget(QLabel("Cantidad de Cerdos:"))
        self.input_qty = QLineEdit() # Simple number input
        self.input_qty.setPlaceholderText("Ej: 5")
        self.btn_gen_rows = QPushButton("Generar Filas")
        self.btn_gen_rows.clicked.connect(self.generate_pig_rows)
        
        control_layout.addWidget(self.input_qty)
        control_layout.addWidget(self.btn_gen_rows)
        self.layout.addLayout(control_layout)
        
        # Scroll area for pigs
        self.scroll = QScrollArea()
        self.pigs_container = QWidget()
        self.pigs_layout = QVBoxLayout(self.pigs_container)
        self.scroll.setWidget(self.pigs_container)
        self.scroll.setWidgetResizable(True)
        self.layout.addWidget(self.scroll)
        
        self.pig_inputs = []
        
        # Footer (Total)
        self.lbl_total_weight = QLabel("Peso Total: 0 kg")
        self.layout.addWidget(self.lbl_total_weight)
        
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.layout.addWidget(self.buttons)

    def generate_pig_rows(self):
        # Clear existing
        for i in reversed(range(self.pigs_layout.count())): 
            self.pigs_layout.itemAt(i).widget().setParent(None)
        self.pig_inputs = []
        
        try:
            qty = int(self.input_qty.text())
        except:
            return
            
        for i in range(qty):
            row = QHBoxLayout()
            lbl = QLabel(f"Cerdo #{i+1}")
            inp = QDoubleSpinBox()
            inp.setMaximum(1000.0)
            inp.setSuffix(" kg")
            inp.valueChanged.connect(self.update_total)
            
            row.addWidget(lbl)
            row.addWidget(inp)
            
            w = QWidget()
            w.setLayout(row)
            self.pigs_layout.addWidget(w)
            self.pig_inputs.append(inp)
            
        self.update_total()
            
    def update_total(self):
        total = sum(inp.value() for inp in self.pig_inputs)
        self.lbl_total_weight.setText(f"Peso Total: {total} kg")

    def get_data(self):
        return {
            "proveedor": self.proveedor_input.text(),
            "peso_total": sum(inp.value() for inp in self.pig_inputs),
            "costo_total": self.costo_input.value(),
            "pig_weights": [inp.value() for inp in self.pig_inputs]
        }

class PigSacrificeDialog(QDialog):
    def __init__(self, lote_id, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Detalle de Cerdos - Sacrificio")
        self.resize(600, 400)
        self.lote_id = lote_id
        self.controller = PigController()
        
        layout = QVBoxLayout(self)
        
        self.lbl_info = QLabel("Seleccione los cerdos a sacrificar:")
        layout.addWidget(self.lbl_info)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Seleccionar", "ID", "Peso", "Estado"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)
        
        btn_layout = QHBoxLayout()
        self.btn_sacrifice = QPushButton("Sacrificar Seleccionados")
        self.btn_sacrifice.clicked.connect(self.sacrifice_selected)
        self.btn_close = QPushButton("Cerrar")
        self.btn_close.clicked.connect(self.accept)
        
        btn_layout.addWidget(self.btn_sacrifice)
        btn_layout.addWidget(self.btn_close)
        layout.addLayout(btn_layout)
        
        self.load_pigs()
        
    def load_pigs(self):
        self.pigs = self.controller.get_pigs_by_lote(self.lote_id)
        self.table.setRowCount(0)
        for row, pig in enumerate(self.pigs):
            self.table.insertRow(row)
            
            # Checkbox item
            chk_widget = QCheckBox()
            chk_widget.setEnabled(pig.estado == "VIVO")
            chk_cell = QWidget()
            chk_layout = QHBoxLayout(chk_cell)
            chk_layout.addWidget(chk_widget)
            chk_layout.setAlignment(Qt.AlignCenter)
            chk_layout.setContentsMargins(0,0,0,0)
            self.table.setCellWidget(row, 0, chk_cell)
            
            # ID
            self.table.setItem(row, 1, QTableWidgetItem(str(pig.id)))
            # Peso
            self.table.setItem(row, 2, QTableWidgetItem(format_weight_kg(pig.peso)))
            # Estado
            self.table.setItem(row, 3, QTableWidgetItem(pig.estado))
            
    def sacrifice_selected(self):
        to_sacrifice = []
        for row in range(self.table.rowCount()):
            # Access checkbox from widget
            widget = self.table.cellWidget(row, 0)
            if chk_widget := widget.layout().itemAt(0).widget(): # Check if widget exists
                 if chk_widget.isChecked():
                    pig_id = int(self.table.item(row, 1).text())
                    to_sacrifice.append(pig_id)
                
        if not to_sacrifice:
            QMessageBox.warning(self, "Aviso", "No hay cerdos seleccionados")
            return
            
        confirm = QMessageBox.question(self, "Confirmar", f"¿Sacrificar {len(to_sacrifice)} cerdos?", 
                                     QMessageBox.Yes | QMessageBox.No)
        
        if confirm == QMessageBox.Yes:
            count = self.controller.sacrifice_pigs(to_sacrifice)
            QMessageBox.information(self, "Éxito", f"{count} cerdos sacrificados.")
            self.load_pigs()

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
        self.table.setColumnCount(8) # Increased for Actions column
        self.table.setHorizontalHeaderLabels(["ID", "Proveedor", "Peso Total", "Disponible", "Cerdos", "Costo Total", "Estado", "Acción"])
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
            self.table.setItem(row, 2, QTableWidgetItem(format_weight_kg(batch.peso_total)))
            self.table.setItem(row, 3, QTableWidgetItem(format_weight_kg(batch.peso_disponible)))
            self.table.setItem(row, 4, QTableWidgetItem(str(batch.cantidad_cerdos)))
            self.table.setItem(row, 5, QTableWidgetItem(format_currency_co(batch.costo_total)))
            self.table.setItem(row, 6, QTableWidgetItem(batch.estado))
            
            # Action Button
            btn_details = QPushButton("Gestionar")
            btn_details.clicked.connect(lambda checked=False, b_id=batch.id: self.open_details(b_id))
            self.table.setCellWidget(row, 7, btn_details)

    def open_details(self, batch_id):
        dialog = PigSacrificeDialog(batch_id, self)
        dialog.exec()
        self.refresh_data()

    def add_batch(self):
        dialog = BatchFormDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            if data["proveedor"] and data["peso_total"] > 0:
                self.controller.create_batch(**data)
                self.refresh_data()
            else:
                QMessageBox.warning(self, "Error", "Datos inválidos (Proveedor requerido, Peso > 0)")
