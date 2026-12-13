"""Tipos de token reconocidos por el analizador léxico de EduGame.

Refleja el inventario de tokens de la especificación (Fase 2 del documento
EduGame): palabras reservadas, identificadores, literales, operadores,
delimitadores y tokens especiales.

"""

from enum import Enum


class TipoToken(Enum):
    # --- Palabras reservadas: delimitadores de bloque (no llevan ;) ---
    KW_JUEGO = "KW_JUEGO"
    KW_ESCENA = "KW_ESCENA"
    KW_INICIAR = "KW_INICIAR"
    KW_BUCLE = "KW_BUCLE"
    KW_DIBUJAR = "KW_DIBUJAR"
    KW_SI = "KW_SI"
    
    KW_SINO = "KW_SINO"
    KW_REPETIR = "KW_REPETIR"
    KW_MIENTRAS = "KW_MIENTRAS"
    KW_AL_PRESIONAR = "KW_AL_PRESIONAR"
    # Sinónimo de KW_AL_PRESIONAR (sintaxis de ejemplo AL_PULSAR $A).
    KW_AL_PULSAR = "KW_AL_PULSAR"
    KW_AL_SOLTAR = "KW_AL_SOLTAR"
    KW_AL_CLICK = "KW_AL_CLICK"
    KW_AL_TOCAR = "KW_AL_TOCAR"
    KW_FIN = "KW_FIN"

    # --- Tipos de datos específicos del lenguaje (declaraciones, terminan en ;) ---
    KW_PERSONAJE = "KW_PERSONAJE"
    KW_OBJETO = "KW_OBJETO"
    KW_FONDO = "KW_FONDO"
    KW_SONIDO = "KW_SONIDO"

    # --- Palabras reservadas: instrucciones (siempre terminan en ;) ---
    KW_MOVER = "KW_MOVER"
    KW_MOSTRAR = "KW_MOSTRAR"
    KW_OCULTAR = "KW_OCULTAR"
    KW_VISIBLE = "KW_VISIBLE"
    KW_INVISIBLE = "KW_INVISIBLE"
    KW_ALTERNAR = "KW_ALTERNAR"
    KW_REPRODUCIR = "KW_REPRODUCIR"
    KW_DETENER = "KW_DETENER"
    KW_GUARDAR = "KW_GUARDAR"

    # --- Palabras reservadas: modificadores, auxiliares y tipos ---
    KW_IMAGEN = "KW_IMAGEN"
    KW_EN = "KW_EN"
    KW_ARCHIVO = "KW_ARCHIVO"
    KW_DERECHA = "KW_DERECHA"
    KW_IZQUIERDA = "KW_IZQUIERDA"
    KW_ARRIBA = "KW_ARRIBA"
    KW_ABAJO = "KW_ABAJO"
    KW_VECES = "KW_VECES"
    KW_NUMERO = "KW_NUMERO"
    KW_TEXTO = "KW_TEXTO"

    # --- Operadores lógicos (palabras reservadas) ---
    OP_Y = "OP_Y"
    OP_O = "OP_O"
    OP_NO = "OP_NO"

    # --- Literales lógicos ---
    LIT_VERDADERO = "LIT_VERDADERO"
    LIT_FALSO = "LIT_FALSO"

    # --- Identificadores y literales ---
    IDENTIFICADOR = "IDENTIFICADOR"
    NUMERO_ENTERO = "NUMERO_ENTERO"
    NUMERO_DECIMAL = "NUMERO_DECIMAL"
    CADENA = "CADENA"
    # Tecla literal: '$' seguido de una letra A-Z o del nombre de una tecla
    # especial (por ejemplo $A, $SHIFT, $ESCAPE, $F1). Es case-insensitive y
    # se normaliza a mayúsculas. Sustituye a la antigua palabra reservada
    # TECLA en los eventos de teclado.
    TECLA = "TECLA"

    # --- Operadores aritméticos, de asignación y relacionales ---
    OP_SUMA = "OP_SUMA"
    OP_RESTA = "OP_RESTA"
    OP_MULT = "OP_MULT"
    OP_DIV = "OP_DIV"
    OP_ASIGNACION = "OP_ASIGNACION"
    OP_MAYOR = "OP_MAYOR"
    OP_MENOR = "OP_MENOR"
    OP_MAYOR_IGUAL = "OP_MAYOR_IGUAL"
    OP_MENOR_IGUAL = "OP_MENOR_IGUAL"
    OP_IGUAL = "OP_IGUAL"
    OP_DIFERENTE = "OP_DIFERENTE"

    # --- Delimitadores y símbolos estructurales ---
    PUNTO_COMA = "PUNTO_COMA"
    PARENTESIS_ABRE = "PARENTESIS_ABRE"
    PARENTESIS_CIERRA = "PARENTESIS_CIERRA"
    COMA = "COMA"
    DOS_PUNTOS = "DOS_PUNTOS"
    # Separador de dimensiones de la ventana en la cabecera de JUEGO
    # (reconocido de forma contextual: x/X entre dos números).
    DIMENSION_SEP = "DIMENSION_SEP"

    # --- Tokens especiales ---
    EOF = "EOF"
    DESCONOCIDO = "DESCONOCIDO"
