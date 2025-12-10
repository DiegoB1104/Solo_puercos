from dataclasses import dataclass
from typing import Optional
from datetime import date

@dataclass
class Cliente:
    """
    Modelo representativo de un Cliente en el sistema.
    """
    id: Optional[int]
    nombre: str
    telefono: Optional[str]
    direccion: Optional[str]
    fecha_registro: Optional[date] = None

    @staticmethod
    def from_row(row):
        """Convierte una fila de base de datos a un objeto Cliente."""
        return Cliente(
            id=row["id"],
            nombre=row["nombre"],
            telefono=row["telefono"],
            direccion=row["direccion"],
            fecha_registro=row["fecha_registro"]
        )
