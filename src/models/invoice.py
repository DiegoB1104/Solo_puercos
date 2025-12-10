from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Factura:
    """
    Modelo de Factura.
    """
    id: Optional[int]
    numero: str
    total: float
    pdf_path: Optional[str] = None
    fecha: Optional[datetime] = None

    @staticmethod
    def from_row(row):
        return Factura(
            id=row["id"],
            numero=row["numero"],
            total=row["total"],
            pdf_path=row["pdf_path"],
            fecha=row["fecha"]
        )
