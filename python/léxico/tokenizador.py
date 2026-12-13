"""Analizador léxico del lenguaje EduGame.

Implementa los autómatas finitos deterministas descritos en la Fase 4 del
documento EduGame, aplicando la regla de coincidencia más larga (Maximal
Munch) y la prioridad de reconocimiento de la Fase 3.

Características del lenguaje:
  * Sensible a mayúsculas para palabras reservadas (solo se reconocen en
    MAYÚSCULAS).
  * Identificadores solo ASCII: [a-zA-Z_][a-zA-Z0-9_]*. El carácter ``_`` por
    sí solo no es un identificador válido.
  * Un identificador que está a una edición de una palabra reservada (por
    ejemplo ``PERSONAJ`` en vez de ``PERSONAJE``) genera un error léxico con
    sugerencia, pero se emite como IDENTIFICADOR para que la fase sintáctica
    también lo diagnostique cuando aparece donde se esperaba una palabra
    reservada.
  * Números enteros y decimales (dígito+ [ "." dígito+ ]). Un número seguido
    inmediatamente por un identificador (p. ej. ``1e5``, ``123abc``) es un
    error léxico.
  * Cadenas delimitadas por comillas dobles en una sola línea.
  * Teclas literales: ``$`` seguido de una letra ASCII y, opcionalmente, más
    letras, dígitos o ``_``. Solo se aceptan una letra A-Z o una tecla
    especial en español (``$A``, ``$MAYUSCULAS``, ``$ESCAPE``, ``$F1``...); la
    comparación es case-insensitive y el lexema se normaliza a mayúsculas.
    Producen el token TECLA y sustituyen a la antigua palabra reservada
    ``TECLA``.
  * Comentarios de línea iniciados con ``//`` (se ignoran) y de bloque
    ``/* ... */`` (se ignoran, pueden abarcar varias líneas).
  * Cualquier carácter no reconocido genera un token DESCONOCIDO y un error
    léxico con línea y columna, y el análisis continúa.
"""

from typing import List, Optional

from . import tabla_errores, tabla_simbolos
from .error_info import TipoError
from .tipo_token import TipoToken
from .token import Token


class Tokenizador:
    def __init__(self, entrada: str):
        self.entrada = entrada
        self.posicion = 0
        self.fila = 1
        self.columna = 1
        self.tokens: List[Token] = []

    # ==================== BUCLE PRINCIPAL ====================

    def tokenizar(self) -> List[Token]:
        while self.posicion < len(self.entrada):
            actual = self.entrada[self.posicion]

            # 1. Espacios en blanco -> ignorar.
            if actual in " \t\r\n":
                self._consumir()
                continue

            # 2. Comentarios de línea (// ...) -> ignorar.
            if actual == "/" and self._peek(1) == "/":
                self._extraer_comentario()
                continue

            # 2b. Comentarios de bloque (/* ... */) -> ignorar.
            if actual == "/" and self._peek(1) == "*":
                self._extraer_comentario_bloque()
                continue

            # 3. Cadenas ("...") -> CADENA.
            if actual == '"':
                self._extraer_cadena()
                continue

            # 4. Números -> NUMERO_ENTERO o NUMERO_DECIMAL.
            if self._es_digito(actual):
                self._extraer_numero()
                continue

            # 5. Identificadores y palabras reservadas (solo ASCII).
            if self._es_inicio_identificador(actual):
                self._extraer_palabra()
                continue

            # 6. Teclas literales ($A, $DERECHA, ...) -> TECLA.
            if actual == "$":
                self._extraer_tecla()
                continue

            # 7. Operadores de dos caracteres (==, !=, >=, <=) antes que
            #    los de un carácter.
            dos_chars = self.entrada[self.posicion:self.posicion + 2]
            if dos_chars in tabla_simbolos.OPERADORES_DOBLES:
                self._extraer_operador(dos_chars)
                continue

            # 8. Operadores y delimitadores simples.
            if actual in tabla_simbolos.OPERADORES or actual in tabla_simbolos.DELIMITADORES:
                self._extraer_operador(actual)
                continue

            # 9. Cualquier otro carácter -> DESCONOCIDO + error léxico.
            self._extraer_desconocido()

        # Fin de archivo: último token de la secuencia.
        self.tokens.append(Token(TipoToken.EOF, "", self.fila, self.columna))
        return self.tokens

    # ==================== LECTURA DE CARACTERES ====================

    def _actual(self) -> Optional[str]:
        """Carácter en la posición actual, o ``None`` si se agotó la entrada."""
        if self.posicion < len(self.entrada):
            return self.entrada[self.posicion]
        return None

    def _peek(self, desplazamiento: int = 1) -> Optional[str]:
        """Carácter situado `desplazamiento` posiciones adelante (sin avanzar)."""
        indice = self.posicion + desplazamiento
        if indice < len(self.entrada):
            return self.entrada[indice]
        return None

    def _consumir(self) -> str:
        """Consume el carácter actual y avanza posición/fila/columna."""
        caracter = self.entrada[self.posicion]
        self.posicion += 1
        if caracter == "\n":
            self.fila += 1
            self.columna = 1
        else:
            self.columna += 1
        return caracter

    # ==================== CLASIFICACIÓN DE CARACTERES (solo ASCII) ====================

    @staticmethod
    def _es_letra(caracter: Optional[str]) -> bool:
        return caracter is not None and ("a" <= caracter <= "z" or "A" <= caracter <= "Z")

    @staticmethod
    def _es_digito(caracter: Optional[str]) -> bool:
        return caracter is not None and "0" <= caracter <= "9"

    def _es_inicio_identificador(self, caracter: str) -> bool:
        return self._es_letra(caracter) or caracter == "_"

    def _es_caracter_identificador(self, caracter: str) -> bool:
        return self._es_letra(caracter) or self._es_digito(caracter) or caracter == "_"

    # ==================== EXTRACTORES ====================

    def _extraer_comentario(self) -> None:
        # Consume "//" y todo hasta el fin de línea (o fin de entrada).
        self._consumir()  # /
        self._consumir()  # /
        while self._actual() is not None and self._actual() != "\n":
            self._consumir()

    def _extraer_comentario_bloque(self) -> None:
        """Consume un comentario de bloque ``/* ... */`` (puede abarcar varias
        líneas). Si no se cierra, se reporta un error léxico."""
        fila_inicio = self.fila
        col_inicio = self.columna
        self._consumir()  # /
        self._consumir()  # *

        cerrado = False
        while self._actual() is not None:
            if self._actual() == "*" and self._peek(1) == "/":
                self._consumir()  # *
                self._consumir()  # /
                cerrado = True
                break
            self._consumir()

        if not cerrado:
            tabla_errores.agregar_error(
                TipoError.LEXICO,
                "Comentario de bloque no cerrado (falta '*/')",
                fila_inicio,
                col_inicio,
            )

    def _extraer_cadena(self) -> None:
        col_inicio = self.columna
        fila_inicio = self.fila
        self._consumir()  # comilla de apertura

        contenido: List[str] = []
        while self._actual() is not None and self._actual() != '"' and self._actual() != "\n":
            contenido.append(self._consumir())

        if self._actual() == '"':
            self._consumir()  # comilla de cierre
            self.tokens.append(
                Token(TipoToken.CADENA, "".join(contenido), fila_inicio, col_inicio)
            )
        else:
            # Cadena no cerrada (salto de línea o fin de archivo).
            tabla_errores.agregar_error(
                TipoError.LEXICO,
                "Cadena no cerrada (falta comilla doble de cierre)",
                fila_inicio,
                col_inicio,
            )
            self.tokens.append(
                Token(
                    TipoToken.DESCONOCIDO,
                    '"' + "".join(contenido),
                    fila_inicio,
                    col_inicio,
                )
            )

    def _extraer_numero(self) -> None:
        col_inicio = self.columna
        fila_inicio = self.fila
        lexema: List[str] = []

        while self._actual() is not None and self._es_digito(self._actual()):
            lexema.append(self._consumir())

        # ¿Número decimal? Requiere al menos un dígito después del punto.
        if self._actual() == "." and self._es_digito(self._peek(1)):
            lexema.append(self._consumir())  # el punto
            while self._actual() is not None and self._es_digito(self._actual()):
                lexema.append(self._consumir())
            self.tokens.append(
                Token(TipoToken.NUMERO_DECIMAL, "".join(lexema), fila_inicio, col_inicio)
            )
            self._verificar_numero_identificador(fila_inicio, col_inicio)
            return

        self.tokens.append(
            Token(TipoToken.NUMERO_ENTERO, "".join(lexema), fila_inicio, col_inicio)
        )

        # Separador de dimensiones contextual ('x' minúscula entre dos
        # números), p. ej. en la cabecera "JUEGO MiJuego 800x600". Solo se
        # reconoce si al entero le sigue una 'x' minúscula y a continuación un
        # dígito; en cualquier otro caso la 'x' forma parte de un identificador.
        if self._actual() == "x" and self._es_digito(self._peek(1)):
            col_x = self.columna
            separador = self._consumir()
            self.tokens.append(
                Token(TipoToken.DIMENSION_SEP, separador, fila_inicio, col_x)
            )
            return

        self._verificar_numero_identificador(fila_inicio, col_inicio)

    def _verificar_numero_identificador(self, fila: int, columna: int) -> None:
        """Rechaza un número seguido inmediatamente por un identificador.

        Por ejemplo ``1e5`` o ``123abc``: un literal numérico no puede ir
        pegado al inicio de un identificador sin separación.
        """
        actual = self._actual()
        if self._es_letra(actual) or actual == "_":
            tabla_errores.agregar_error(
                TipoError.LEXICO,
                "Un número no puede ir seguido inmediatamente de un identificador",
                fila,
                columna,
            )

    def _extraer_tecla(self) -> None:
        """Reconoce y valida una tecla literal ``$`` + nombre (p. ej. ``$A``).

        El autómata exige que el ``$`` vaya seguido inmediatamente por una letra
        ASCII; después se admiten letras, dígitos y ``_`` para formar el nombre.
        El nombre debe ser una sola letra A-Z o una tecla especial del catálogo
        en español (``ESCAPE``, ``MAYUSCULAS``, ``ESPACIO``, ``INTRO``,
        ``F1``...). La comparación es case-insensitive y el lexema se normaliza
        a mayúsculas. Si el ``$`` no va seguido de una letra, o el nombre no
        está en el catálogo, se reporta un error léxico y se emite un token
        DESCONOCIDO.
        """
        col_inicio = self.columna
        fila_inicio = self.fila
        lexema: List[str] = [self._consumir()]  # '$'

        if self._actual() is None or not self._es_letra(self._actual()):
            tabla_errores.agregar_error(
                TipoError.LEXICO,
                "Tecla no válida: se esperaba una letra después de '$'",
                fila_inicio,
                col_inicio,
            )
            self.tokens.append(
                Token(TipoToken.DESCONOCIDO, "".join(lexema), fila_inicio, col_inicio)
            )
            return

        while (
            self._actual() is not None
            and self._es_caracter_identificador(self._actual())
        ):
            lexema.append(self._consumir())

        texto = "".join(lexema)
        if tabla_simbolos.es_tecla_valida(texto):
            self.tokens.append(
                Token(
                    TipoToken.TECLA,
                    tabla_simbolos.normalizar_tecla(texto),
                    fila_inicio,
                    col_inicio,
                )
            )
            return

        tabla_errores.agregar_error(
            TipoError.LEXICO,
            f"Tecla no válida: '{texto}'. Use una letra A-Z o una tecla "
            "especial (ESCAPE, TABULADOR, ESPACIO, INTRO, RETROCESO, SUPRIMIR, "
            "INSERTAR, INICIO, FINAL, PAGINA_ARRIBA, PAGINA_ABAJO, MAYUSCULAS, "
            "CONTROL, ALT, F1...F12)",
            fila_inicio,
            col_inicio,
        )
        self.tokens.append(
            Token(TipoToken.DESCONOCIDO, texto, fila_inicio, col_inicio)
        )

    def _extraer_palabra(self) -> None:
        col_inicio = self.columna
        fila_inicio = self.fila
        lexema: List[str] = []

        while self._actual() is not None and self._es_caracter_identificador(self._actual()):
            lexema.append(self._consumir())

        palabra = "".join(lexema)

        # '_' por sí solo no es un identificador válido.
        if palabra == "_":
            tabla_errores.agregar_error(
                TipoError.LEXICO,
                "'_' por sí solo no es un identificador válido",
                fila_inicio,
                col_inicio,
            )
            self.tokens.append(
                Token(TipoToken.DESCONOCIDO, palabra, fila_inicio, col_inicio)
            )
            return

        # Palabras reservadas: sensibles a mayúsculas (solo MAYÚSCULAS).
        tipo = tabla_simbolos.PALABRAS_RESERVADAS.get(palabra)
        if tipo is not None:
            self.tokens.append(Token(tipo, palabra, fila_inicio, col_inicio))
        else:
            # Un identificador que está a una edición de una palabra reservada
            # se diagnostica también en la fase léxica (con sugerencia). El
            # token sigue siendo IDENTIFICADOR para que la fase sintáctica
            # pueda reportar además el error de estructura correspondiente.
            sugerida = tabla_errores.buscar_reservada_mal_escrita(palabra)
            if sugerida is not None:
                tabla_errores.agregar_error(
                    TipoError.LEXICO,
                    f"Posible palabra reservada mal escrita: '{palabra}'",
                    fila_inicio,
                    col_inicio,
                    sugerencia=f"¿Quisiste decir '{sugerida}'?",
                )
            # Identificador: se conserva el caso original.
            self.tokens.append(
                Token(TipoToken.IDENTIFICADOR, palabra, fila_inicio, col_inicio)
            )

    def _extraer_operador(self, lexema: str) -> None:
        col_inicio = self.columna
        for _ in lexema:
            self._consumir()

        tipo = tabla_simbolos.OPERADORES.get(lexema) or tabla_simbolos.DELIMITADORES.get(lexema)
        if tipo is None:  # no debería ocurrir; por robustez
            tipo = TipoToken.DESCONOCIDO
        self.tokens.append(Token(tipo, lexema, self.fila, col_inicio))

    def _extraer_desconocido(self) -> None:
        col_inicio = self.columna
        fila_inicio = self.fila
        caracter = self._consumir()
        tabla_errores.agregar_error(
            TipoError.LEXICO,
            f"Carácter no reconocido: '{caracter}'",
            fila_inicio,
            col_inicio,
        )
        self.tokens.append(
            Token(TipoToken.DESCONOCIDO, caracter, fila_inicio, col_inicio)
        )
