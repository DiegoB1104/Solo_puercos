from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Venta:
    """
    Modelo de Venta.
    """
    id: Optional[int]
    lote_id: int
    tipo_producto: str
    peso_vendido: float
    precio_por_kg: float
    total: float
    cliente_id: Optional[int] = None
    nombre_cliente_directo: Optional[str] = None
    numero_factura: Optional[str] = None
    fecha_venta: Optional[datetime] = None

    @staticmethod
    def from_row(row):
        return Venta(
            id=row["id"],
            lote_id=row["lote_id"],
            tipo_producto=row["tipo_producto"],
            peso_vendido=row["peso_vendido"],
            precio_por_kg=row["precio_por_kg"],
            total=row["total"],
            cliente_id=row["cliente_id"],
            nombre_cliente_directo=row["nombre_cliente_directo"],
            numero_factura=row["numero_factura"],
            fecha_venta=row["fecha_venta"]
        )
