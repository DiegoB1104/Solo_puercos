import sys
import os
from PySide6.QtWidgets import QApplication
from src.database.setup import create_tables
from src.ui.main_window import MainWindow

def main():
    # Asegurar que la estructura de DB existe
    create_tables()
    
    # Iniciar App
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
