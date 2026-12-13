"""Analizador léxico del lenguaje EduGame (paquete Python)."""

from .error_info import ErrorInfo, TipoError
from .tabla_errores import (
    agregar_error,
    buscar_reservada_mal_escrita,
    buscar_sugerencia,
    cantidad_advertencias,
    cantidad_errores,
    limpiar,
    obtener_errores,
    obtener_errores_por_tipo,
    tiene_errores,
)
from .tabla_simbolos import (
    DELIMITADORES,
    OPERADORES,
    OPERADORES_DOBLES,
    PALABRAS_RESERVADAS,
    TECLAS_ESPECIALES,
    TECLAS_FUNCION,
    es_apertura_bloque,
    es_tecla_valida,
    es_tipo_dato,
    normalizar_tecla,
    obtener_delimitador_id,
    obtener_lexema_id,
    obtener_operador_id,
)
from .tipo_token import TipoToken
from .token import Token
from .tokenizador import Tokenizador

__all__ = [
    "Token",
    "TipoToken",
    "Tokenizador",
    "ErrorInfo",
    "TipoError",
    "PALABRAS_RESERVADAS",
    "OPERADORES",
    "OPERADORES_DOBLES",
    "DELIMITADORES",
    "obtener_lexema_id",
    "obtener_operador_id",
    "obtener_delimitador_id",
    "obtener_errores",
    "obtener_errores_por_tipo",
    "agregar_error",
    "limpiar",
    "cantidad_errores",
    "cantidad_advertencias",
    "tiene_errores",
    "buscar_sugerencia",
    "buscar_reservada_mal_escrita",
    "es_tipo_dato",
    "es_apertura_bloque",
    "es_tecla_valida",
    "normalizar_tecla",
    "TECLAS_ESPECIALES",
    "TECLAS_FUNCION",
]
