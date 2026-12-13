"""Información de un error o advertencia."""

from enum import Enum
from typing import Optional


class TipoError(Enum):
    LEXICO = "LEXICO"
    SINTACTICO = "SINTACTICO"
    SEMANTICO = "SEMANTICO"
    ADVERTENCIA = "ADVERTENCIA"


class ErrorInfo:
    def __init__(
        self,
        tipo: TipoError,
        mensaje: str,
        fila: int,
        columna: int,
        sugerencia: Optional[str] = None,
    ):
        self.tipo = tipo
        self.mensaje = mensaje
        self.fila = fila
        self.columna = columna
        self.sugerencia = sugerencia

    def tiene_sugerencia(self) -> bool:
        return self.sugerencia is not None and self.sugerencia != ""
