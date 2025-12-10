from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Venta:
    """
    Modelo de Venta.
    """
    estado_pago: str = "PAGADO"
    monto_pagado: float = 0.0
    monto_pendiente: float = 0.0
    id: Optional[int] = None
    tipo_producto: str = ""
    peso_vendido: float = 0.0
    precio_por_kg: float = 0.0
    total: float = 0.0
    cliente_id: Optional[int] = None
    nombre_cliente_directo: Optional[str] = None
    numero_factura: Optional[str] = None
    fecha_venta: Optional[datetime] = None

    @staticmethod
    def from_row(row):
        return Venta(
            id=row["id"],
            tipo_producto=row["tipo_producto"],
            peso_vendido=row["peso_vendido"],
            precio_por_kg=row["precio_por_kg"],
            total=row["total"],
            cliente_id=row["cliente_id"],
            nombre_cliente_directo=row["nombre_cliente_directo"],
            numero_factura=row["numero_factura"],
            fecha_venta=row["fecha_venta"],
            estado_pago=row["estado_pago"] if "estado_pago" in row.keys() else "PAGADO",
            monto_pagado=row["monto_pagado"] if "monto_pagado" in row.keys() else row["total"],
            monto_pendiente=row["monto_pendiente"] if "monto_pendiente" in row.keys() else 0.0
        )
