import unittest
from datetime import date
from src.models.batch import Lote
from src.models.sale import Venta

class TestModels(unittest.TestCase):
    
    def test_lote_costo_por_kg(self):
        """Prueba el cálculo de costo por kg."""
        lote = Lote(id=1, proveedor="Test", peso_total=100.0, peso_disponible=100.0, 
                    costo_total=500000.0, costo_por_kg=0.0)
        lote.calcular_costo_por_kg()
        self.assertEqual(lote.costo_por_kg, 5000.0)

    def test_lote_actualizacion_peso(self):
        """Prueba que el peso se descuente y el estado cambie."""
        lote = Lote(id=1, proveedor="Test", peso_total=100.0, peso_disponible=100.0, 
                    costo_total=500000.0, costo_por_kg=5000.0)
        
        # Venta normal
        lote.actualizar_peso(50.0)
        self.assertEqual(lote.peso_disponible, 50.0)
        self.assertEqual(lote.estado, "ACTIVO")
        
        # Venta que agota
        lote.actualizar_peso(50.0)
        self.assertEqual(lote.peso_disponible, 0.0)
        self.assertEqual(lote.estado, "AGOTADO")

    def test_lote_actualizacion_casi_cero(self):
        """Prueba tolerancia de punto flotante."""
        lote = Lote(id=1, proveedor="Test", peso_total=10.0, peso_disponible=10.0, 
                    costo_total=10.0, costo_por_kg=1.0)
        lote.actualizar_peso(9.995)
        self.assertEqual(lote.estado, "AGOTADO")

if __name__ == '__main__':
    unittest.main()
