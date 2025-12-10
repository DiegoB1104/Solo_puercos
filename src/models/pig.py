from dataclasses import dataclass
from typing import Optional

@dataclass
class Pig:
    """
    Modelo de Cerdo individual.
    """
    id: Optional[int]
    lote_id: int
    peso: float
    estado: str = "VIVO" # VIVO, SACRIFICADO

    @staticmethod
    def from_row(row):
        return Pig(
            id=row["id"],
            lote_id=row["lote_id"],
            peso=row["peso"],
            estado=row["estado"]
        )
