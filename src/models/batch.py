from dataclasses import dataclass
from typing import Optional
from datetime import date

@dataclass
class Lote:
    """
    Modelo de Lote de cerdos.
    """
    id: Optional[int]
    proveedor: str
    peso_total: float
    peso_disponible: float
    cantidad_cerdos: int
    costo_total: float
    costo_por_kg: float
    fecha_compra: Optional[date] = None
    estado: str = "ACTIVO"

    def calcular_costo_por_kg(self):
        """Calcula el costo por kg basado en costo total y peso total."""
        if self.peso_total > 0:
            self.costo_por_kg = self.costo_total / self.peso_total
        else:
            self.costo_por_kg = 0.0

    def actualizar_peso(self, peso_vendido: float):
        """Descuenta peso y actualiza estado si es necesario."""
        self.peso_disponible -= peso_vendido
        if self.peso_disponible <= 0.01: # Tolerancia pequeña
            self.peso_disponible = 0
            self.estado = "AGOTADO"

    @staticmethod
    def from_row(row):
        return Lote(
            id=row["id"],
            proveedor=row["proveedor"],
            peso_total=row["peso_total"],
            peso_disponible=row["peso_disponible"],
            cantidad_cerdos=row["cantidad_cerdos"],
            costo_total=row["costo_total"],
            costo_por_kg=row["costo_por_kg"],
            fecha_compra=row["fecha_compra"],
            estado=row["estado"]
        )
