from dataclasses import dataclass
from datetime import datetime

@dataclass
class Pago:
    """Modelo de Pago"""
    id: int
    venta_id: int
    monto: float
    fecha: datetime

    @staticmethod
    def from_row(row):
        return Pago(
            id=row["id"],
            venta_id=row["venta_id"],
            monto=row["monto"],
            fecha=row["fecha"]
        )
