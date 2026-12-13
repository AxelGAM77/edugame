"""Tabla de símbolos del lenguaje EduGame.

Contiene las palabras reservadas, los operadores y los delimitadores
definidos en la especificación (Fase 2 del documento EduGame). Las palabras
reservadas son **sensibles a mayúsculas**: solo se reconocen escritas en
MAYÚSCULAS (``JUEGO``); ``juego`` o ``Juego`` son identificadores.

Nota: ``TECLA`` ya no es una palabra reservada; las teclas se escriben como
literales con ``$`` (por ejemplo ``$A``) y se clasifican con el token TECLA.
Las teclas especiales usan nombres en español (``$ESPACIO``, ``$INTRO``...).
"""

from .tipo_token import TipoToken

# ==================== PALABRAS RESERVADAS ====================
# Mapea el lexema (exacto, en mayúsculas) al token específico que le
# corresponde. El orden de inserción se conserva y se usa para obtener el
# identificador interno (LexId) de cada palabra reservada. Las palabras
# reservadas son sensibles a mayúsculas: solo las MAYÚSCULAS se reconocen.

PALABRAS_RESERVADAS = {
    # Delimitadores de bloque
    "JUEGO": TipoToken.KW_JUEGO,
    "ESCENA": TipoToken.KW_ESCENA,
    "INICIAR": TipoToken.KW_INICIAR,
    "BUCLE": TipoToken.KW_BUCLE,
    "DIBUJAR": TipoToken.KW_DIBUJAR,
    "SI": TipoToken.KW_SI,
    "SINO": TipoToken.KW_SINO,
    "REPETIR": TipoToken.KW_REPETIR,
    "MIENTRAS": TipoToken.KW_MIENTRAS,
    "AL_PRESIONAR": TipoToken.KW_AL_PRESIONAR,
    # Sinónimo de AL_PRESIONAR (ejemplo: AL_PULSAR $A).
    "AL_PULSAR": TipoToken.KW_AL_PULSAR,
    "AL_SOLTAR": TipoToken.KW_AL_SOLTAR,
    "AL_CLICK": TipoToken.KW_AL_CLICK,
    "AL_TOCAR": TipoToken.KW_AL_TOCAR,
    "FIN": TipoToken.KW_FIN,
    # Instrucciones
    "PERSONAJE": TipoToken.KW_PERSONAJE,
    "OBJETO": TipoToken.KW_OBJETO,
    "FONDO": TipoToken.KW_FONDO,
    "SONIDO": TipoToken.KW_SONIDO,
    "MOVER": TipoToken.KW_MOVER,
    "MOSTRAR": TipoToken.KW_MOSTRAR,
    "OCULTAR": TipoToken.KW_OCULTAR,
    "VISIBLE": TipoToken.KW_VISIBLE,
    "INVISIBLE": TipoToken.KW_INVISIBLE,
    "ALTERNAR": TipoToken.KW_ALTERNAR,
    "REPRODUCIR": TipoToken.KW_REPRODUCIR,
    "DETENER": TipoToken.KW_DETENER,
    "GUARDAR": TipoToken.KW_GUARDAR,
    # Modificadores, auxiliares y tipos
    "IMAGEN": TipoToken.KW_IMAGEN,
    "EN": TipoToken.KW_EN,
    "ARCHIVO": TipoToken.KW_ARCHIVO,
    "DERECHA": TipoToken.KW_DERECHA,
    "IZQUIERDA": TipoToken.KW_IZQUIERDA,
    "ARRIBA": TipoToken.KW_ARRIBA,
    "ABAJO": TipoToken.KW_ABAJO,
    # "TECLA" ya no es palabra reservada: las teclas se escriben como literales
    # con '$' (por ejemplo $A) y producen el token TECLA.
    "VECES": TipoToken.KW_VECES,
    "NUMERO": TipoToken.KW_NUMERO,
    "TEXTO": TipoToken.KW_TEXTO,
    # Operadores lógicos
    "Y": TipoToken.OP_Y,
    "O": TipoToken.OP_O,
    "NO": TipoToken.OP_NO,
    # Literales lógicos
    "VERDADERO": TipoToken.LIT_VERDADERO,
    "FALSO": TipoToken.LIT_FALSO,
}

# ==================== OPERADORES ====================
# Operadores de símbolos (los operadores lógicos Y/O/NO se resuelven mediante
# la tabla de palabras reservadas). Nota: los operadores de dos caracteres
# (==, !=, >=, <=) deben reconocerse antes que los de un carácter.

OPERADORES = {
    "+": TipoToken.OP_SUMA,
    "-": TipoToken.OP_RESTA,
    "*": TipoToken.OP_MULT,
    "/": TipoToken.OP_DIV,
    "=": TipoToken.OP_ASIGNACION,
    ">": TipoToken.OP_MAYOR,
    "<": TipoToken.OP_MENOR,
    ">=": TipoToken.OP_MAYOR_IGUAL,
    "<=": TipoToken.OP_MENOR_IGUAL,
    "==": TipoToken.OP_IGUAL,
    "!=": TipoToken.OP_DIFERENTE,
}

# Operadores que requieren un segundo carácter para formarse.
OPERADORES_DOBLES = ("==", "!=", ">=", "<=")

# ==================== DELIMITADORES ====================

DELIMITADORES = {
    ";": TipoToken.PUNTO_COMA,
    "(": TipoToken.PARENTESIS_ABRE,
    ")": TipoToken.PARENTESIS_CIERRA,
    ",": TipoToken.COMA,
    ":": TipoToken.DOS_PUNTOS,
}

# ==================== TECLAS ====================
# Una tecla literal es '$' + una sola letra ASCII (A-Z) o '$' + el nombre de
# una tecla especial, todas en español. La comparación es case-insensitive y el
# lexema se normaliza a mayúsculas ($espacio -> $ESPACIO).

TECLAS_ESPECIALES = frozenset(
    {
        "ESCAPE",
        "TABULADOR",
        "ESPACIO",
        "INTRO",
        "RETROCESO",
        "SUPRIMIR",
        "INSERTAR",
        "INICIO",
        "FINAL",
        "PAGINA_ARRIBA",
        "PAGINA_ABAJO",
        "MAYUSCULAS",
        "CONTROL",
        "ALT",
        # Flechas.
        "ARRIBA",
        "ABAJO",
        "IZQUIERDA",
        "DERECHA",
    }
)

# Teclas de función F1..F12.
TECLAS_FUNCION = frozenset(f"F{numero}" for numero in range(1, 13))


def _nombre_tecla(lexema: str) -> str:
    """Devuelve el nombre de la tecla sin el '$' y normalizado a mayúsculas."""
    nombre = lexema[1:] if lexema.startswith("$") else lexema
    return nombre.upper()


def es_tecla_valida(lexema: str) -> bool:
    """Indica si el lexema es una tecla permitida ($A, $SHIFT, $ESCAPE...)."""
    nombre = _nombre_tecla(lexema)
    if len(nombre) == 1:
        return "A" <= nombre <= "Z"
    return nombre in TECLAS_ESPECIALES or nombre in TECLAS_FUNCION


def normalizar_tecla(lexema: str) -> str:
    """Devuelve el lexema canónico de una tecla: '$' + nombre en mayúsculas."""
    return "$" + _nombre_tecla(lexema)


# ==================== CONJUNTOS DE CARACTERES ====================
# Solo se admiten letras y dígitos ASCII (a-z, A-Z, 0-9); ñ, Ñ y las letras
# acentuadas no forman parte de identificadores ni palabras reservadas.

LETRAS_ASCII = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
DIGITOS_ASCII = frozenset("0123456789")

# ==================== LOOKUP POR ID ====================

def _indice_de(mapa: dict, valor: str) -> int:
    """Devuelve el índice de `valor` entre las claves de `mapa`, o -1."""
    try:
        return list(mapa.keys()).index(valor)
    except ValueError:
        return -1


def obtener_lexema_id(lexema: str) -> int:
    """Índice de una palabra reservada (las palabras reservadas son sensibles
    a mayúsculas: se comparan exactamente)."""
    return _indice_de(PALABRAS_RESERVADAS, lexema)


def obtener_operador_id(operador: str) -> int:
    return _indice_de(OPERADORES, operador)


def obtener_delimitador_id(delimitador: str) -> int:
    return _indice_de(DELIMITADORES, delimitador)


# ==================== VERIFICACIONES ====================

# Palabras que abren un bloque (delimitadores de bloque).
APERTURAS_BLOQUE = frozenset(
    {
        "JUEGO", "ESCENA", "INICIAR", "BUCLE", "DIBUJAR", "SI", "SINO",
        "REPETIR", "MIENTRAS", "AL_PRESIONAR", "AL_PULSAR", "AL_SOLTAR",
        "AL_CLICK", "AL_TOCAR",
    }
)

# Palabras reservadas que designan tipos de dato.
TIPOS_DATO = frozenset({"NUMERO", "TEXTO"})


def es_apertura_bloque(lexema: str) -> bool:
    """Indica si el lexema abre un bloque (comparación exacta, sensible a
    mayúsculas)."""
    return lexema in APERTURAS_BLOQUE


def es_tipo_dato(lexema: str) -> bool:
    """Indica si el lexema es un tipo de dato (comparación exacta)."""
    return lexema in TIPOS_DATO
