from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, 
                               QTableWidgetItem, QPushButton, QLineEdit, QLabel, 
                               QHeaderView, QMessageBox, QDialog, QFormLayout, QDialogButtonBox)
from PySide6.QtCore import Qt
from src.controllers.client_controller import ClientController

class ClientFormDialog(QDialog):
    def __init__(self, parent=None, client=None):
        super().__init__(parent)
        self.setWindowTitle("Nuevo Cliente" if not client else "Editar Cliente")
        self.client = client
        self.layout = QFormLayout(self)
        
        self.nombre_input = QLineEdit(client.nombre if client else "")
        self.telefono_input = QLineEdit(client.telefono if client else "")
        self.direccion_input = QLineEdit(client.direccion if client else "")
        
        self.layout.addRow("Nombre:", self.nombre_input)
        self.layout.addRow("Teléfono:", self.telefono_input)
        self.layout.addRow("Dirección:", self.direccion_input)
        
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.layout.addRow(self.buttons)

    def get_data(self):
        return {
            "nombre": self.nombre_input.text(),
            "telefono": self.telefono_input.text(),
            "direccion": self.direccion_input.text()
        }

class ClientsWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.controller = ClientController()
        self.init_ui()
        self.refresh_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Toolbar
        toolbar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar cliente por nombre...")
        self.search_input.textChanged.connect(self.search_clients)
        
        btn_add = QPushButton("Nuevo Cliente")
        btn_add.clicked.connect(self.add_client)
        
        toolbar.addWidget(self.search_input)
        toolbar.addWidget(btn_add)
        layout.addLayout(toolbar)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Nombre", "Teléfono", "Dirección", "Acciones"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        layout.addWidget(self.table)

    def refresh_data(self):
        clients = self.controller.get_all_clients()
        self.populate_table(clients)

    def search_clients(self):
        term = self.search_input.text()
        if term:
            clients = self.controller.search_clients(term)
        else:
            clients = self.controller.get_all_clients()
        self.populate_table(clients)

    def populate_table(self, clients):
        self.table.setRowCount(0)
        for row, client in enumerate(clients):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(client.id)))
            self.table.setItem(row, 1, QTableWidgetItem(client.nombre))
            self.table.setItem(row, 2, QTableWidgetItem(client.telefono or ""))
            self.table.setItem(row, 3, QTableWidgetItem(client.direccion or ""))
            
            # Action Buttons
            btn_edit = QPushButton("Editar")
            btn_edit.setObjectName("ActionEdit")
            btn_edit.clicked.connect(lambda _, c=client: self.edit_client(c))
            
            btn_delete = QPushButton("Eliminar")
            btn_delete.setObjectName("ActionDelete")
            btn_delete.clicked.connect(lambda _, c=client: self.delete_client(c))
            
            # cell widget container
            container = QWidget()
            layout = QHBoxLayout(container)
            layout.setContentsMargins(2, 2, 2, 2)
            layout.addWidget(btn_edit)
            layout.addWidget(btn_delete)
            
            self.table.setCellWidget(row, 4, container)

    def delete_client(self, client):
        reply = QMessageBox.question(self, "Confirmar", 
                                   f"¿Seguro que desea eliminar a {client.nombre}?",
                                   QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.controller.delete_client(client.id)
            self.refresh_data()

    def add_client(self):
        dialog = ClientFormDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            if data["nombre"]:
                self.controller.create_client(**data)
                self.refresh_data()
            else:
                QMessageBox.warning(self, "Error", "El nombre es obligatorio")

    def edit_client(self, client):
        dialog = ClientFormDialog(self, client)
        if dialog.exec():
            data = dialog.get_data()
            if data["nombre"]:
                self.controller.update_client(client.id, **data)
                self.refresh_data()
            else:
                QMessageBox.warning(self, "Error", "El nombre es obligatorio")
