"""Registro de errores con sugerencias basadas en distancia de Levenshtein.

Adaptado al inventario de tokens de la especificación EduGame (las palabras
reservadas se comparan normalizadas a mayúsculas).
"""

from typing import List, Optional

from . import tabla_simbolos
from .error_info import ErrorInfo, TipoError

errores: List[ErrorInfo] = []


# ==================== REGISTRAR ERRORES ====================

def agregar_error(
    tipo: TipoError,
    mensaje: str,
    fila: int,
    columna: int,
    sugerencia: Optional[str] = None,
) -> None:
    errores.append(ErrorInfo(tipo, mensaje, fila, columna, sugerencia))


# ==================== SUGERENCIAS ====================

def buscar_sugerencia(palabra: str) -> Optional[str]:
    """Sugiere la palabra reservada más cercana a `palabra` (normalizada)."""
    palabra = palabra.upper()
    mejor: Optional[str] = None
    mejor_distancia = float("inf")

    for lexema in tabla_simbolos.PALABRAS_RESERVADAS:
        dist = levenshtein(palabra, lexema)
        if dist < mejor_distancia and dist <= 3:
            mejor_distancia = dist
            mejor = lexema

    return mejor


def buscar_reservada_mal_escrita(
    palabra: str, distancia_maxima: int = 1
) -> Optional[str]:
    """Devuelve la palabra reservada más cercana si `palabra` parece una
    palabra reservada mal escrita.

    Solo se consideran candidatas las palabras reservadas de cuatro o más
    letras y los lexemas sin dígitos, para no confundir identificadores
    legítimos como ``TEXTO1`` con la palabra reservada ``TEXTO``. Tampoco se
    marcan los identificadores que solo difieren de una palabra reservada en
    las mayúsculas (``juego``, ``Juego``): la especificación los considera
    identificadores válidos.

    Para limitar los falsos positivos se exige además que el lexema esté
    escrito totalmente en MAYÚSCULAS o que sea un truncamiento de la palabra
    reservada (``PERSONAJ``, ``personaj``, ``ESCEN``).
    """
    if len(palabra) < 4 or any(caracter.isdigit() for caracter in palabra):
        return None

    normalizada = palabra.upper()
    if normalizada in tabla_simbolos.PALABRAS_RESERVADAS:
        return None

    # Para reducir falsos positivos solo se marcan:
    #   * identificadores escritos completamente en MAYÚSCULAS (el estilo de
    #     las palabras reservadas), o
    #   * truncamientos de una palabra reservada (``personaj``, ``escen``).
    # Así no se confunden identificadores habituales en minúsculas como
    # ``algo`` (a una edición de ``ALTO``) con una errata.
    es_mayusculas = palabra == palabra.upper()
    es_truncamiento = any(
        lexema.startswith(normalizada) and len(normalizada) < len(lexema)
        for lexema in tabla_simbolos.PALABRAS_RESERVADAS
        if len(lexema) >= 4
    )
    if not (es_mayusculas or es_truncamiento):
        return None

    mejor: Optional[str] = None
    mejor_distancia = distancia_maxima + 1

    for lexema in tabla_simbolos.PALABRAS_RESERVADAS:
        if len(lexema) < 4:
            continue
        # Un identificador que empieza por la palabra reservada es una
        # extensión legítima (plurales como SONIDOS o PERSONAJES), no una
        # errata de la palabra reservada.
        if normalizada.startswith(lexema):
            continue
        dist = levenshtein(normalizada, lexema)
        if dist <= distancia_maxima and dist < mejor_distancia:
            mejor_distancia = dist
            mejor = lexema

    return mejor


# ==================== DISTANCIA DE LEVENSHTEIN ====================

def levenshtein(s1: str, s2: str) -> int:
    len1, len2 = len(s1), len(s2)
    dp = [[0] * (len2 + 1) for _ in range(len1 + 1)]

    for i in range(len1 + 1):
        dp[i][0] = i
    for j in range(len2 + 1):
        dp[0][j] = j

    for i in range(1, len1 + 1):
        for j in range(1, len2 + 1):
            costo = 0 if s1[i - 1] == s2[j - 1] else 1
            dp[i][j] = min(
                dp[i - 1][j] + 1,          # eliminar
                dp[i][j - 1] + 1,          # insertar
                dp[i - 1][j - 1] + costo,  # reemplazar
            )

    return dp[len1][len2]


# ==================== CONSULTAS ====================

def obtener_errores() -> List[ErrorInfo]:
    return list(errores)


def obtener_errores_por_tipo(tipo: TipoError) -> List[ErrorInfo]:
    return [e for e in errores if e.tipo == tipo]


def cantidad_errores() -> int:
    return len(errores)


def cantidad_advertencias() -> int:
    return sum(1 for e in errores if e.tipo == TipoError.ADVERTENCIA)


def tiene_errores() -> bool:
    return any(e.tipo != TipoError.ADVERTENCIA for e in errores)


def limpiar() -> None:
    errores.clear()
