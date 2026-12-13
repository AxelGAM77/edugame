"""Representación de un token léxico."""

from dataclasses import dataclass

from .tipo_token import TipoToken


@dataclass
class Token:
    tipo: TipoToken
    lexema: str
    fila: int
    columna: int

    def __str__(self) -> str:
        return (
            f"Token{{tipo={self.tipo.value}, lexema='{self.lexema}', "
            f"fila={self.fila}, columna={self.columna}}}"
        )
