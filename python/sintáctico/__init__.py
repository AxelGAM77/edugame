"""Analizador sintáctico del lenguaje EduGame (paquete Python).

Proporciona el parser por descenso recursivo que consume la secuencia de tokens
del analizador léxico y construye un árbol de sintaxis (NodoAST), reportando los
errores sintácticos en la tabla de errores compartida.
"""

from typing import List, Tuple

from léxico import Tokenizador, tabla_errores
from léxico.error_info import ErrorInfo

from .nodo_ast import NodoAST
from .parser import ParserSintactico

__all__ = ["NodoAST", "ParserSintactico", "analizar"]


def analizar(codigo: str) -> Tuple[NodoAST, List[ErrorInfo]]:
    """Analiza `codigo` (léxica y sintácticamente) y devuelve ``(ast, errores)``.

    Ejecuta el analizador léxico y, a continuación, el sintáctico. Devuelve el
    árbol de sintaxis resultante y la lista completa de errores (léxicos y
    sintácticos) registrados.
    """
    tabla_errores.limpiar()
    tokens = Tokenizador(codigo).tokenizar()
    ast = ParserSintactico(tokens).parsear()
    return ast, tabla_errores.obtener_errores()
