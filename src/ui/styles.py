# Estilos globales de la aplicación (QSS)
# Paleta:
# - Fondo Principal: #F4F6F8
# - Rojo Corporativo (Accent): #D32F2F
# - Azul oscuro (Headers): #263238
# - Blanco (Tarjetas): #FFFFFF
# - Texto Principal: #37474F

STYLESHEET = """
QMainWindow {
    background-color: #F4F6F8;
}

QWidget {
    font-family: 'Segoe UI', 'Roboto', sans-serif;
    font-size: 14px;
    color: #37474F;
}

/* --- TABS --- */
QTabWidget::pane {
    border: 1px solid #CFD8DC;
    background: white;
    border-radius: 5px;
    margin-top: -1px;
}

QTabBar::tab {
    background: #ECEFF1;
    color: #546E7A;
    padding: 10px 20px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    margin-right: 2px;
    font-weight: 600;
}

QTabBar::tab:selected {
    background: white;
    color: #D32F2F; /* Rojo marca activo */
    border-bottom: 2px solid #D32F2F;
}

QTabBar::tab:hover {
    background: #FAFAFA;
}

/* --- TARJETAS DASHBOARD --- */
QFrame#StatCard {
    background-color: white;
    border-radius: 8px;
    border: 1px solid #ECEFF1;
    /* No podemos usar box-shadow real en QSS basico de QFrame, 
       pero el borde y color ayudan. */
}

QLabel#StatTitle {
    color: #78909C;
    font-size: 13px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

QLabel#StatValue {
    color: #D32F2F;
    font-size: 28px;
    font-weight: 800;
}

/* --- TABLAS --- */
QTableWidget {
    background-color: white;
    gridline-color: #ECEFF1;
    selection-background-color: #FFEBEE; /* Rojo muy suave seleccionado */
    selection-color: #B71C1C;
    border: 1px solid #CFD8DC;
    border-radius: 4px;
    alternate-background-color: #FAFAFA;
}

QHeaderView::section {
    background-color: #263238; /* Encabezado oscuro profesional */
    color: white;
    padding: 10px;
    border: none;
    font-weight: 600;
    font-size: 13px;
}

QTableWidget::item {
    padding: 5px;
}

/* --- BOTONES --- */
QPushButton {
    background-color: #f5f5f5; /* Button default neutral */
    color: #333;
    border: 1px solid #ccc;
    padding: 8px 16px;
    border-radius: 6px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #e0e0e0;
}

/* Botón Primario (Acciones principales) */
QPushButton[text="Nuevo Cliente"], QPushButton[text="Registrar Nuevo Lote"], QPushButton[text="REGISTRAR VENTA"] {
    background-color: #D32F2F;
    color: white;
    border: 1px solid #B71C1C;
}

QPushButton[text="Nuevo Cliente"]:hover, QPushButton[text="Registrar Nuevo Lote"]:hover, QPushButton[text="REGISTRAR VENTA"]:hover {
    background-color: #C62828;
}

/* Acciones en Tabla */
QPushButton#ActionEdit {
    background-color: #FF9800;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}
QPushButton#ActionEdit:hover {
    background-color: #F57C00;
}

/* --- INPUTS --- */
QLineEdit, QComboBox, QDoubleSpinBox, QDateEdit {
    padding: 10px;
    border: 1px solid #CFD8DC;
    border-radius: 6px;
    background-color: white;
    selection-background-color: #D32F2F;
}

QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {
    border: 2px solid #D32F2F;
}

QGroupBox {
    font-weight: bold;
    border: 1px solid #CFD8DC;
    border-radius: 6px;
    margin-top: 12px;
    background-color: white;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
    color: #455A64;
}
"""
