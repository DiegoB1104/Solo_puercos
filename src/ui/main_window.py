from PySide6.QtWidgets import QMainWindow, QTabWidget, QVBoxLayout, QWidget
from src.ui.styles import STYLESHEET
from src.ui.dashboard_widget import DashboardWidget
from src.ui.sales_widget import SalesWidget
from src.ui.clients_widget import ClientsWidget
from src.ui.batches_widget import BatchesWidget
from src.ui.sales_history_widget import SalesHistoryWidget
from src.ui.cartera_widget import CarteraWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Puercos Benavides - Sistema de Gestión")
        self.resize(1280, 720)
        
        # Aplicar estilos
        self.setStyleSheet(STYLESHEET)
        
        # Widget Central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Tabs
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        # Inicializar Widgets (Lazy loading podría ser mejor, pero esto es simple)
        self.dashboard_tab = DashboardWidget()
        self.sales_tab = SalesWidget()
        self.clients_tab = ClientsWidget()
        self.cartera_tab = CarteraWidget()
        self.batches_tab = BatchesWidget()
        self.history_tab = SalesHistoryWidget()
        
        self.tabs.addTab(self.dashboard_tab, "📊 Dashboard")
        self.tabs.addTab(self.sales_tab, "💰 Ventas")
        self.tabs.addTab(self.history_tab, "📅 HISTORIAL DE VENTAS")
        self.tabs.addTab(self.clients_tab, "👥 Clientes")
        self.tabs.addTab(self.cartera_tab, "👥 Cartera")
        self.tabs.addTab(self.batches_tab, "🐷 Lotes (Inventario)")
        
        # Conectar señales si es necesario (ej: al cambiar de tab actualizar datos)
        self.tabs.currentChanged.connect(self.on_tab_change)

    def on_tab_change(self, index):
        """Actualizar datos al cambiar de pestaña."""
        widget = self.tabs.widget(index)
        if hasattr(widget, "refresh_data"):
            widget.refresh_data()
