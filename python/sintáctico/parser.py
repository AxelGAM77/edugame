"""Analizador sintáctico (parser) del lenguaje EduGame.

Implementa un parser por descenso recursivo que construye un árbol de sintaxis
(NodoAST) y reporta errores sintácticos con línea y columna (registrados en la
tabla de errores compartida con el analizador léxico).

Gramática implementada (forma de Backus-Naur extendida)::

    programa          := KW_JUEGO IDENT entero 'x' entero
                         (declaracion | declaracion_var | evento)* escena* KW_FIN EOF

    escena            := KW_ESCENA IDENT bloque* KW_FIN
    bloque            := bloque_iniciar | bloque_bucle | bloque_dibujar
                         | evento | declaracion

    bloque_iniciar    := KW_INICIAR sentencia* KW_FIN
    bloque_bucle      := KW_BUCLE sentencia* KW_FIN
    bloque_dibujar    := KW_DIBUJAR sentencia* KW_FIN

    evento            := KW_AL_PRESIONAR TECLA sentencia* KW_FIN
                       | KW_AL_PULSAR   TECLA sentencia* KW_FIN
                       | KW_AL_SOLTAR   TECLA sentencia* KW_FIN
                       | KW_AL_CLICK    sentencia* KW_FIN
                       | KW_AL_TOCAR    IDENT ',' IDENT sentencia* KW_FIN

    tecla             := TECLA                  (literal $A, $DERECHA, $ESPACIO...)

    declaracion       := KW_PERSONAJE IDENT [KW_IMAGEN CADENA [KW_EN numero ',' numero]] ;
                       | KW_OBJETO   IDENT [KW_IMAGEN CADENA [KW_EN numero ',' numero]] ;
                       | KW_FONDO    [KW_IMAGEN] CADENA ;
                       | KW_SONIDO   IDENT [KW_ARCHIVO CADENA] ;

    declaracion_var   := (KW_NUMERO | KW_TEXTO) IDENT ["=" expresion] ;

    sentencia         := declaracion | declaracion_var | asignacion
                       | mover | mostrar | visible | invisible | alternar
                       | ocultar | reproducir | detener | guardar
                       | bloque_si | bloque_repetir | bloque_mientras
                       | evento

    asignacion        := IDENT "=" expresion ;
    mover             := KW_MOVER IDENT direccion [entero] ;
    mostrar           := KW_MOSTRAR (CADENA | IDENT) [KW_EN numero ',' numero] ;
    visible           := KW_VISIBLE IDENT ;
    invisible         := KW_INVISIBLE IDENT ;
    alternar          := KW_ALTERNAR IDENT ;
    ocultar           := KW_OCULTAR IDENT ;
    reproducir        := KW_REPRODUCIR IDENT ;
    detener           := KW_DETENER IDENT ;
    guardar           := KW_GUARDAR ;

    bloque_si         := KW_SI expresion ':' sentencia*
                         (KW_SINO KW_SI expresion ':' sentencia*)*
                         [KW_SINO ':' sentencia*] KW_FIN
    bloque_repetir    := KW_REPETIR entero KW_VECES ':' sentencia* KW_FIN
    bloque_mientras   := KW_MIENTRAS expresion ':' sentencia* KW_FIN

    direccion         := KW_DERECHA | KW_IZQUIERDA | KW_ARRIBA | KW_ABAJO
    entero            := NUMERO_ENTERO
    numero            := NUMERO_ENTERO | NUMERO_DECIMAL

    expresion         := or
    or                := and (OP_O and)*
    and               := relacional (OP_Y relacional)*
    relacional        := suma (OP_IGUAL | OP_DIFERENTE | OP_MAYOR | OP_MENOR
                             | OP_MAYOR_IGUAL | OP_MENOR_IGUAL) suma )?
    suma              := mult ((OP_SUMA | OP_RESTA) mult)*
    mult              := unario ((OP_MULT | OP_DIV) unario)*
    unario            := (OP_NO | OP_RESTA)* primario
    primario          := numero | CADENA | LIT_VERDADERO | LIT_FALSO
                       | IDENT | PARENTESIS_ABRE expresion PARENTESIS_CIERRA

Notas:
  * Las palabras reservadas son sensibles a mayúsculas (solo MAYÚSCULAS).
  * El token TECLA representa una tecla literal (``$A``, ``$MAYUSCULAS``, ...)
    y sustituye a la antigua palabra reservada TECLA en los eventos de teclado.
    Las teclas especiales usan nombres en español (``$ESPACIO``, ``$INTRO``...).
  * ``AL_PULSAR`` es un sinónimo de ``AL_PRESIONAR``.
  * Solo ``SI``, ``SINO``, ``SINO SI``, ``REPETIR`` y ``MIENTRAS`` abren su
    cuerpo con ``:``. Los demás bloques (``JUEGO``, ``ESCENA``, ``INICIAR``,
    ``BUCLE``, ``DIBUJAR`` y los eventos) no lo usan.
  * Los eventos (``AL_PRESIONAR``, ``AL_PULSAR``, ``AL_SOLTAR``, ``AL_CLICK`` y
    ``AL_TOCAR``) son sintácticamente válidos en cualquier bloque (``ESCENA``,
    ``INICIAR``, ``BUCLE``, ``DIBUJAR``, etc.). Su ubicación permitida es una
    cuestión semántica que el parser no valida.
  * Solo puede haber un ``INICIAR``, un ``BUCLE`` y un ``DIBUJAR`` por escena.
  * Las dimensiones de ``JUEGO``, la velocidad de ``MOVER`` y el número de
    repeticiones de ``REPETIR`` son números enteros.
  * ``PERSONAJE``, ``OBJETO`` y ``SONIDO`` son tipos de datos específicos del
    lenguaje: se declaran con un nombre y, opcionalmente, se inicializan con
    ``IMAGEN "..." [EN x, y]`` (personajes y objetos) o ``ARCHIVO "..."``
    (sonidos). ``FONDO`` siempre lleva la ruta de la imagen.
  * ``MOSTRAR`` admite una cadena de texto o un identificador (p. ej. una
    variable de tipo ``TEXTO``); para mostrar/ocultar entidades se usan
    ``VISIBLE``, ``INVISIBLE`` y ``ALTERNAR``.
  * ``SINO SI <expr> :`` encadena ramas (else-if) y ``SINO :`` es la rama final;
    toda la cadena cierra con un único ``FIN``.
  * Los tokens DESCONOCIDO (errores léxicos ya reportados) se ignoran durante
    el análisis sintáctico.
  * El token EOF se trata como fin de la entrada; tras el ``FIN`` que cierra
    JUEGO se exige EOF.
  * Ante un error se registra el diagnóstico y se aplica recuperación en modo
    pánico: se descartan tokens hasta el siguiente ``;``, ``FIN`` o palabra que
    inicia un bloque/sentencia, y se continúa el análisis.
  * La recuperación nunca consume el ``;``, el ``FIN`` ni el inicio de la
    siguiente sentencia/bloque: esos tokens quedan para que el llamador cierre
    la construcción o reanude el análisis, de modo que un error no "se coma"
    los errores posteriores.
  * Tras una recuperación se suprime el diagnóstico en cascada que aparecería
    al volver a fallar justo en uno de esos límites (por ejemplo, el ``;`` que
    ya se esperaba): se reporta un solo error por construcción defectuosa.
"""

from typing import List, Optional

from léxico import tabla_errores
from léxico.error_info import TipoError
from léxico.tabla_simbolos import PALABRAS_RESERVADAS
from léxico.tipo_token import TipoToken
from léxico.token import Token

from .nodo_ast import NodoAST

# Conjuntos de tokens útiles para el análisis.
_TIPOS_NUMERO = frozenset({TipoToken.NUMERO_ENTERO, TipoToken.NUMERO_DECIMAL})
_DIRECCIONES = frozenset({
    TipoToken.KW_DERECHA,
    TipoToken.KW_IZQUIERDA,
    TipoToken.KW_ARRIBA,
    TipoToken.KW_ABAJO,
})
_COMPARACIONES = frozenset({
    TipoToken.OP_IGUAL,
    TipoToken.OP_DIFERENTE,
    TipoToken.OP_MAYOR,
    TipoToken.OP_MENOR,
    TipoToken.OP_MAYOR_IGUAL,
    TipoToken.OP_MENOR_IGUAL,
})

# Palabras que inician un bloque (útil para la recuperación en modo pánico).
_INICIO_BLOQUE = frozenset({
    TipoToken.KW_JUEGO,
    TipoToken.KW_ESCENA,
    TipoToken.KW_INICIAR,
    TipoToken.KW_BUCLE,
    TipoToken.KW_DIBUJAR,
    TipoToken.KW_SI,
    TipoToken.KW_SINO,
    TipoToken.KW_REPETIR,
    TipoToken.KW_MIENTRAS,
    TipoToken.KW_AL_PRESIONAR,
    TipoToken.KW_AL_PULSAR,
    TipoToken.KW_AL_SOLTAR,
    TipoToken.KW_AL_CLICK,
    TipoToken.KW_AL_TOCAR,
})

# Palabras que inician una sentencia (instrucción o declaración).
_INICIO_SENTENCIA = frozenset({
    TipoToken.KW_PERSONAJE,
    TipoToken.KW_OBJETO,
    TipoToken.KW_FONDO,
    TipoToken.KW_SONIDO,
    TipoToken.KW_NUMERO,
    TipoToken.KW_TEXTO,
    TipoToken.KW_MOVER,
    TipoToken.KW_MOSTRAR,
    TipoToken.KW_OCULTAR,
    TipoToken.KW_VISIBLE,
    TipoToken.KW_INVISIBLE,
    TipoToken.KW_ALTERNAR,
    TipoToken.KW_REPRODUCIR,
    TipoToken.KW_DETENER,
    TipoToken.KW_GUARDAR,
    TipoToken.KW_SI,
    TipoToken.KW_REPETIR,
    TipoToken.KW_MIENTRAS,
})

# Palabras que inician un evento (también son sentencias válidas en cualquier
# bloque; su ubicación es una cuestión semántica, no sintáctica).
_EVENTOS = frozenset({
    TipoToken.KW_AL_PRESIONAR,
    TipoToken.KW_AL_PULSAR,
    TipoToken.KW_AL_SOLTAR,
    TipoToken.KW_AL_CLICK,
    TipoToken.KW_AL_TOCAR,
})


class ParserSintactico:
    """Analizador sintáctico por descenso recursivo.

    Recibe la secuencia de tokens producida por el analizador léxico
    (:class:`léxico.Tokenizador`) y construye el árbol de sintaxis.
    """

    def __init__(self, tokens: List[Token]):
        # Se descartan los tokens DESCONOCIDO: ya fueron reportados por el
        # analizador léxico y no aportan estructura sintáctica.
        self.tokens = [t for t in tokens if t.tipo != TipoToken.DESCONOCIDO]
        self.posicion = 0
        # True justo después de una recuperación de error; sirve para no
        # reportar diagnósticos en cascada sobre un límite de sincronización.
        self._recuperado = False

    # ==================== API PÚBLICA ====================

    def parsear(self) -> NodoAST:
        """Analiza la entrada y devuelve la raíz del árbol de sintaxis."""
        try:
            return self._parsear_programa()
        except RecursionError:
            # Una entrada con un anidamiento enorme (p. ej. miles de
            # paréntesis) agota la pila. Se reporta como error sintáctico en
            # lugar de abortar el análisis con una excepción sin diagnóstico.
            tok = self._actual()
            tabla_errores.agregar_error(
                TipoError.SINTACTICO,
                "La entrada está demasiado anidada (se superó el límite de recursión)",
                tok.fila,
                tok.columna,
            )
            return NodoAST("Programa")

    # ==================== UTILIDADES DE LECTURA ====================

    def _actual(self) -> Token:
        if self.posicion < len(self.tokens):
            return self.tokens[self.posicion]
        # Fin de entrada: se devuelve un token EOF sintético.
        return Token(TipoToken.EOF, "", 0, 0)

    def _peek(self, desplazamiento: int = 1) -> Token:
        indice = self.posicion + desplazamiento
        if indice < len(self.tokens):
            return self.tokens[indice]
        return Token(TipoToken.EOF, "", 0, 0)

    def _consumir(self) -> Token:
        tok = self._actual()
        if self.posicion < len(self.tokens):
            self.posicion += 1
            # Al avanzar de verdad se sale del estado de recuperación.
            self._recuperado = False
        return tok

    def _coincidir(self, tipo: TipoToken, lexema: Optional[str] = None) -> bool:
        tok = self._actual()
        if tok.tipo != tipo:
            return False
        return lexema is None or tok.lexema == lexema

    def _consumir_si(self, tipo: TipoToken, lexema: Optional[str] = None) -> Optional[Token]:
        if self._coincidir(tipo, lexema):
            return self._consumir()
        return None

    def _esperar(self, tipo: TipoToken, mensaje: str, lexema: Optional[str] = None) -> Token:
        """Consume un token del tipo esperado o registra un error sintáctico.

        En caso de error se devuelve un token sintético del tipo esperado (con
        lexema vacío) para que el árbol pueda construirse de forma tolerante.
        """
        tok = self._actual()
        if tok.tipo == tipo and (lexema is None or tok.lexema == lexema):
            return self._consumir()
        self._reportar(mensaje, tok)
        return Token(tipo, "", tok.fila, tok.columna)

    @staticmethod
    def _es_limite(tok: Token) -> bool:
        """Indica si `tok` es un punto seguro de sincronización."""
        return (
            tok.tipo in (TipoToken.EOF, TipoToken.KW_FIN, TipoToken.PUNTO_COMA)
            or tok.tipo in _INICIO_BLOQUE
            or tok.tipo in _INICIO_SENTENCIA
        )

    def _reportar(self, mensaje: str, token: Optional[Token] = None) -> None:
        """Registra un error, salvo que sea una cascada del error anterior.

        Si se acaba de recuperar de un error y el token actual ya es un límite
        (``;``, ``FIN``, ``EOF`` o inicio de sentencia/bloque), el fallo es
        consecuencia del mismo problema y no se reporta de nuevo.
        """
        tok = token or self._actual()
        if self._recuperado and self._es_limite(tok):
            return
        self._error(mensaje, tok)

    def _error(self, mensaje: str, token: Optional[Token] = None) -> None:
        tok = token or self._actual()
        fila = tok.fila if tok else 0
        columna = tok.columna if tok else 0

        sugerencia: Optional[str] = None
        if tok is not None and tok.tipo == TipoToken.IDENTIFICADOR:
            sugerida = tabla_errores.buscar_sugerencia(tok.lexema)
            if sugerida is not None:
                sugerencia = f"¿Quisiste decir '{sugerida}'?"

        tabla_errores.agregar_error(
            TipoError.SINTACTICO, mensaje, fila, columna, sugerencia=sugerencia
        )
        self._sincronizar()

    def _error_y_avanzar(self, mensaje: str, token: Optional[Token] = None) -> None:
        """Reporta un error y garantiza que la posición avance al menos un token.

        Se usa en los puntos donde el llamador no consume nada tras el error
        (por ejemplo, un token inesperado en un bucle de escena o de programa);
        así se evita tanto un bucle infinito como perder la construcción
        siguiente cuando el token actual ya era un límite de sincronización.
        """
        posicion = self.posicion
        self._error(mensaje, token)
        if self.posicion == posicion:
            self._consumir()

    def _sincronizar(self) -> None:
        """Recuperación en modo pánico: descarta tokens hasta un punto seguro.

        Los límites son ``;``, ``FIN``, ``EOF`` y las palabras que inician un
        bloque o una sentencia. El token que provoca el error se descarta para
        garantizar progreso, pero los límites **no** se consumen: quedan para
        que el llamador cierre la construcción o reanude el análisis. De este
        modo un error no elimina las sentencias (ni sus errores) posteriores.
        """
        actual = self._actual()
        # Ya estamos en un punto seguro: no se consume nada (si el token actual
        # es, por ejemplo, el inicio de la siguiente sentencia, debe quedar
        # intacto para que se analice después).
        if self._es_limite(actual):
            self._recuperado = True
            return

        # Descarta el token problemático (evita bucles infinitos).
        self._consumir()

        while not self._es_limite(self._actual()):
            self._consumir()

        self._recuperado = True

    # ==================== PREDICADOS ====================

    @staticmethod
    def _es_numero(tok: Token) -> bool:
        return tok.tipo in _TIPOS_NUMERO

    def _es_inicio_declaracion(self) -> bool:
        return self._actual().tipo in (
            TipoToken.KW_PERSONAJE,
            TipoToken.KW_OBJETO,
            TipoToken.KW_FONDO,
            TipoToken.KW_SONIDO,
        )

    def _es_inicio_sentencia(self) -> bool:
        tok = self._actual()
        if tok.tipo in _INICIO_SENTENCIA:
            return True
        # Asignación: IDENT = ...
        if tok.tipo == TipoToken.IDENTIFICADOR:
            return self._peek(1).tipo == TipoToken.OP_ASIGNACION
        return False

    @staticmethod
    def _es_reservada_minusculas(tok: Token) -> bool:
        """True si el token es un identificador que coincide con una palabra
        reservada escrita en minúsculas (p. ej. ``en`` en vez de ``EN``)."""
        return (
            tok.tipo == TipoToken.IDENTIFICADOR
            and tok.lexema != tok.lexema.upper()
            and tok.lexema.upper() in PALABRAS_RESERVADAS
        )

    @staticmethod
    def _es_reservada_mal_escrita(tok: Token) -> bool:
        """True si el token parece una palabra reservada mal escrita (p. ej.
        ``PERSONAJ`` en vez de ``PERSONAJE``)."""
        return (
            tok.tipo == TipoToken.IDENTIFICADOR
            and tabla_errores.buscar_reservada_mal_escrita(tok.lexema) is not None
        )

    # ==================== PROGRAMA ====================

    def _parsear_programa(self) -> NodoAST:
        programa = NodoAST("Programa")

        self._esperar(TipoToken.KW_JUEGO, "Se esperaba 'JUEGO' al inicio del programa")

        cabecera = NodoAST("Cabecera")
        nombre = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba el nombre del juego después de 'JUEGO'")
        cabecera.agregar_hijo(NodoAST("Nombre", nombre.lexema))
        ancho = self._esperar_entero("Se esperaba un número entero para el ancho de la ventana")
        cabecera.agregar_hijo(NodoAST("Ancho", ancho.lexema))
        self._esperar(TipoToken.DIMENSION_SEP, "Se esperaba 'x' entre el ancho y el alto")
        alto = self._esperar_entero("Se esperaba un número entero para el alto de la ventana")
        cabecera.agregar_hijo(NodoAST("Alto", alto.lexema))
        programa.agregar_hijo(cabecera)

        # Declaraciones globales (entidades y variables) y escenas, en
        # cualquier orden.
        while self._actual().tipo not in (TipoToken.KW_FIN, TipoToken.EOF):
            if self._es_inicio_declaracion():
                programa.agregar_hijo(self._parsear_declaracion())
            elif self._actual().tipo in (TipoToken.KW_NUMERO, TipoToken.KW_TEXTO):
                programa.agregar_hijo(self._parsear_declaracion_variable())
            elif self._actual().tipo == TipoToken.KW_ESCENA:
                programa.agregar_hijo(self._parsear_escena())
            elif self._actual().tipo in _EVENTOS:
                # La ubicación de un evento es una restricción semántica, no
                # sintáctica: aquí también se acepta.
                programa.agregar_hijo(self._parsear_evento())
            elif self._actual().tipo == TipoToken.PUNTO_COMA and self._recuperado:
                # Terminador de la declaración defectuosa ya diagnosticada:
                # se consume sin repetir el error.
                self._consumir()
            else:
                self._error_y_avanzar(
                    f"Se esperaba una declaración, una variable o 'ESCENA', se encontró '{self._actual().lexema}'"
                )

        self._esperar(TipoToken.KW_FIN, "Se esperaba 'FIN' para cerrar el bloque JUEGO")

        # El 'FIN' que cierra JUEGO debe ir seguido del fin de la entrada.
        if self._actual().tipo != TipoToken.EOF:
            self._error_y_avanzar(
                f"Se esperaba el fin del archivo después de 'FIN', se encontró '{self._actual().lexema}'"
            )
        return programa

    # ==================== ESCENA ====================

    def _parsear_escena(self) -> NodoAST:
        escena = NodoAST("Escena")
        self._esperar(TipoToken.KW_ESCENA, "Se esperaba 'ESCENA'")
        nombre = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba el nombre de la escena después de 'ESCENA'")
        escena.agregar_hijo(NodoAST("Nombre", nombre.lexema))

        # No puede haber más de un INICIAR, BUCLE o DIBUJAR por escena.
        bloques_vistos = set()
        while self._actual().tipo not in (TipoToken.KW_FIN, TipoToken.EOF):
            tok = self._actual()
            if tok.tipo == TipoToken.PUNTO_COMA and self._recuperado:
                # Terminador de la declaración defectuosa ya diagnosticada.
                self._consumir()
                continue
            if tok.tipo in (TipoToken.KW_INICIAR, TipoToken.KW_BUCLE, TipoToken.KW_DIBUJAR):
                if tok.tipo in bloques_vistos:
                    tabla_errores.agregar_error(
                        TipoError.SINTACTICO,
                        f"Ya existe un bloque '{tok.lexema}' en esta ESCENA",
                        tok.fila,
                        tok.columna,
                    )
                bloques_vistos.add(tok.tipo)
            escena.agregar_hijo(self._parsear_bloque())

        self._esperar(TipoToken.KW_FIN, "Se esperaba 'FIN' para cerrar la ESCENA")
        return escena

    def _parsear_bloque(self) -> NodoAST:
        tok = self._actual()
        if tok.tipo == TipoToken.KW_INICIAR:
            return self._parsear_bloque_simple("Iniciar", TipoToken.KW_INICIAR)
        if tok.tipo == TipoToken.KW_BUCLE:
            return self._parsear_bloque_bucle()
        if tok.tipo == TipoToken.KW_DIBUJAR:
            return self._parsear_bloque_simple("Dibujar", TipoToken.KW_DIBUJAR)
        if tok.tipo in _EVENTOS:
            return self._parsear_evento()
        if self._es_inicio_declaracion():
            return self._parsear_declaracion()
        self._error_y_avanzar(f"Token inesperado en la escena: '{tok.lexema}'", tok)
        return NodoAST("Error")

    # ==================== BLOQUES ====================

    def _parsear_bloque_simple(self, nombre: str, tipo: TipoToken) -> NodoAST:
        bloque = NodoAST(nombre)
        self._consumir()  # palabra que abre el bloque

        while self._actual().tipo not in (TipoToken.KW_FIN, TipoToken.EOF):
            bloque.agregar_hijo(self._parsear_sentencia())

        self._esperar(TipoToken.KW_FIN, f"Se esperaba 'FIN' para cerrar {nombre}")
        return bloque

    def _parsear_bloque_bucle(self) -> NodoAST:
        bloque = NodoAST("Bucle")
        self._consumir()  # BUCLE

        while self._actual().tipo not in (TipoToken.KW_FIN, TipoToken.EOF):
            if self._actual().tipo in _EVENTOS:
                bloque.agregar_hijo(self._parsear_evento())
            else:
                bloque.agregar_hijo(self._parsear_sentencia())

        self._esperar(TipoToken.KW_FIN, "Se esperaba 'FIN' para cerrar BUCLE")
        return bloque

    # ==================== EVENTOS ====================

    def _parsear_evento(self) -> NodoAST:
        tok = self._actual()
        evento = NodoAST("Evento", tok.lexema)
        self._consumir()  # AL_PRESIONAR | AL_SOLTAR | AL_CLICK | AL_TOCAR

        if tok.tipo in (
            TipoToken.KW_AL_PRESIONAR,
            TipoToken.KW_AL_PULSAR,
            TipoToken.KW_AL_SOLTAR,
        ):
            tecla = self._esperar(
                TipoToken.TECLA,
                "Se esperaba una tecla literal ($A, $DERECHA, $ESPACIO, ...) en el evento",
            )
            evento.agregar_hijo(NodoAST("Tecla", tecla.lexema))
        elif tok.tipo == TipoToken.KW_AL_TOCAR:
            entidad1 = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba la primera entidad en AL_TOCAR")
            self._esperar(TipoToken.COMA, "Se esperaba ',' entre las entidades de AL_TOCAR")
            entidad2 = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba la segunda entidad en AL_TOCAR")
            evento.agregar_hijo(NodoAST("Entidad", entidad1.lexema))
            evento.agregar_hijo(NodoAST("Entidad", entidad2.lexema))
        # AL_CLICK no lleva argumentos.

        while self._actual().tipo not in (TipoToken.KW_FIN, TipoToken.EOF):
            evento.agregar_hijo(self._parsear_sentencia())

        self._esperar(TipoToken.KW_FIN, "Se esperaba 'FIN' para cerrar el evento")
        return evento

    def _esperar_direccion(self, mensaje: str) -> str:
        tok = self._actual()
        if tok.tipo in _DIRECCIONES:
            self._consumir()
            return tok.lexema
        self._reportar(mensaje, tok)
        return ""

    # ==================== DECLARACIONES ====================

    def _parsear_declaracion(self) -> NodoAST:
        tok = self._actual()
        declaracion = NodoAST("Declaracion", tok.lexema)
        self._consumir()  # PERSONAJE | OBJETO | FONDO | SONIDO

        if tok.tipo in (TipoToken.KW_PERSONAJE, TipoToken.KW_OBJETO):
            nombre = self._esperar(TipoToken.IDENTIFICADOR, f"Se esperaba el nombre del {tok.lexema.lower()}")
            declaracion.agregar_hijo(NodoAST("Identificador", nombre.lexema))
            # IMAGEN (y su posición EN x, y) son opcionales.
            if self._coincidir(TipoToken.KW_IMAGEN):
                self._consumir()
                imagen = self._esperar(TipoToken.CADENA, "Se esperaba la ruta de la imagen (cadena)")
                declaracion.agregar_hijo(NodoAST("Imagen", imagen.lexema))
                if self._coincidir(TipoToken.KW_EN):
                    self._consumir()
                    posicion = NodoAST("Posicion")
                    posicion.agregar_hijo(NodoAST("Numero", self._esperar_numero("Se esperaba la coordenada X").lexema))
                    self._esperar(TipoToken.COMA, "Se esperaba ',' entre las coordenadas")
                    posicion.agregar_hijo(NodoAST("Numero", self._esperar_numero("Se esperaba la coordenada Y").lexema))
                    declaracion.agregar_hijo(posicion)
        elif tok.tipo == TipoToken.KW_SONIDO:
            nombre = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba el nombre del sonido")
            declaracion.agregar_hijo(NodoAST("Identificador", nombre.lexema))
            # ARCHIVO es opcional.
            if self._coincidir(TipoToken.KW_ARCHIVO):
                self._consumir()
                archivo = self._esperar(TipoToken.CADENA, "Se esperaba la ruta del archivo de sonido (cadena)")
                declaracion.agregar_hijo(NodoAST("Archivo", archivo.lexema))
        elif tok.tipo == TipoToken.KW_FONDO:
            # FONDO [IMAGEN] cadena ;
            self._consumir_si(TipoToken.KW_IMAGEN)
            fondo = self._esperar(TipoToken.CADENA, "Se esperaba la ruta del fondo (cadena)")
            declaracion.agregar_hijo(NodoAST("Cadena", fondo.lexema))

        # Diagnóstico claro si se escribió una palabra reservada en minúsculas
        # (las palabras reservadas solo se reconocen en MAYÚSCULAS).
        if self._es_reservada_minusculas(self._actual()):
            tok_err = self._actual()
            self._reportar(
                f"La palabra reservada '{tok_err.lexema.upper()}' debe escribirse en MAYÚSCULAS",
                tok_err,
            )
            while self._actual().tipo not in (
                TipoToken.PUNTO_COMA,
                TipoToken.KW_FIN,
                TipoToken.EOF,
            ):
                self._consumir()

        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de la declaración")
        return declaracion

    # ==================== SENTENCIAS ====================

    def _parsear_sentencia(self) -> NodoAST:
        tok = self._actual()

        # Un ';' suelto ya no es una sentencia vacía válida. Si aparece justo
        # después de recuperarse de un error, es el terminador de la sentencia
        # defectuosa ya reportada: se consume sin repetir el diagnóstico.
        if tok.tipo == TipoToken.PUNTO_COMA:
            if self._recuperado:
                self._consumir()
                return NodoAST("Vacio")
            self._error_y_avanzar("Sentencia vacía: no se permite un ';' suelto", tok)
            return NodoAST("Error")

        if tok.tipo in (
            TipoToken.KW_PERSONAJE,
            TipoToken.KW_OBJETO,
            TipoToken.KW_FONDO,
            TipoToken.KW_SONIDO,
        ):
            return self._parsear_declaracion()
        if tok.tipo in (TipoToken.KW_NUMERO, TipoToken.KW_TEXTO):
            return self._parsear_declaracion_variable()
        if tok.tipo == TipoToken.IDENTIFICADOR:
            if self._es_reservada_mal_escrita(tok):
                self._error_y_avanzar(
                    f"Palabra reservada mal escrita: '{tok.lexema}'", tok
                )
                return NodoAST("Error")
            return self._parsear_asignacion()
        if tok.tipo == TipoToken.KW_MOVER:
            return self._parsear_mover()
        if tok.tipo == TipoToken.KW_MOSTRAR:
            return self._parsear_mostrar()
        if tok.tipo == TipoToken.KW_OCULTAR:
            return self._parsear_ocultar()
        if tok.tipo == TipoToken.KW_VISIBLE:
            return self._parsear_visible()
        if tok.tipo == TipoToken.KW_INVISIBLE:
            return self._parsear_invisible()
        if tok.tipo == TipoToken.KW_ALTERNAR:
            return self._parsear_alternar()
        if tok.tipo == TipoToken.KW_REPRODUCIR:
            return self._parsear_reproducir()
        if tok.tipo == TipoToken.KW_DETENER:
            return self._parsear_detener()
        if tok.tipo == TipoToken.KW_GUARDAR:
            return self._parsear_guardar()
        if tok.tipo == TipoToken.KW_SI:
            return self._parsear_bloque_si()
        if tok.tipo == TipoToken.KW_REPETIR:
            return self._parsear_bloque_repetir()
        if tok.tipo == TipoToken.KW_MIENTRAS:
            return self._parsear_bloque_mientras()
        if tok.tipo in _EVENTOS:
            return self._parsear_evento()

        self._error_y_avanzar(f"Sentencia no reconocida: '{tok.lexema}'", tok)
        return NodoAST("Error")

    def _parsear_declaracion_variable(self) -> NodoAST:
        tipo = self._consumir()  # NUMERO | TEXTO
        declaracion = NodoAST("DeclaracionVariable", tipo.lexema)

        nombre = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba el nombre de la variable")
        declaracion.agregar_hijo(NodoAST("Identificador", nombre.lexema))

        if self._coincidir(TipoToken.OP_ASIGNACION):
            self._consumir()
            declaracion.agregar_hijo(self._parsear_expresion())

        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de la declaración de variable")
        return declaracion

    def _parsear_asignacion(self) -> NodoAST:
        asignacion = NodoAST("Asignacion")
        nombre = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba un identificador en la asignación")
        asignacion.agregar_hijo(NodoAST("Identificador", nombre.lexema))

        self._esperar(TipoToken.OP_ASIGNACION, "Se esperaba '=' en la asignación")
        asignacion.agregar_hijo(self._parsear_expresion())

        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de la asignación")
        return asignacion

    def _parsear_mover(self) -> NodoAST:
        mover = NodoAST("Mover")
        self._consumir()  # MOVER

        entidad = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba la entidad a mover después de 'MOVER'")
        mover.agregar_hijo(NodoAST("Entidad", entidad.lexema))

        direccion = self._esperar_direccion("Se esperaba una dirección después de la entidad")
        mover.agregar_hijo(NodoAST("Direccion", direccion))

        if self._actual().tipo == TipoToken.NUMERO_ENTERO:
            velocidad = self._consumir()
            mover.agregar_hijo(NodoAST("Velocidad", velocidad.lexema))
        elif self._actual().tipo == TipoToken.NUMERO_DECIMAL:
            tok = self._actual()
            self._consumir()
            tabla_errores.agregar_error(
                TipoError.SINTACTICO,
                "La velocidad debe ser un número entero",
                tok.fila,
                tok.columna,
            )

        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de MOVER")
        return mover

    def _parsear_mostrar(self) -> NodoAST:
        mostrar = NodoAST("Mostrar")
        self._consumir()  # MOSTRAR

        tok = self._actual()
        if tok.tipo == TipoToken.CADENA:
            self._consumir()
            mostrar.agregar_hijo(NodoAST("Cadena", tok.lexema))
        elif tok.tipo == TipoToken.IDENTIFICADOR:
            self._consumir()
            mostrar.agregar_hijo(NodoAST("Identificador", tok.lexema))
        else:
            self._reportar("Se esperaba una cadena o un identificador después de 'MOSTRAR'")

        if self._coincidir(TipoToken.KW_EN):
            self._consumir()
            posicion = NodoAST("Posicion")
            posicion.agregar_hijo(NodoAST("Numero", self._esperar_numero("Se esperaba la coordenada X").lexema))
            self._esperar(TipoToken.COMA, "Se esperaba ',' entre las coordenadas")
            posicion.agregar_hijo(NodoAST("Numero", self._esperar_numero("Se esperaba la coordenada Y").lexema))
            mostrar.agregar_hijo(posicion)

        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de MOSTRAR")
        return mostrar

    def _parsear_ocultar(self) -> NodoAST:
        ocultar = NodoAST("Ocultar")
        self._consumir()  # OCULTAR
        entidad = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba la entidad a ocultar después de 'OCULTAR'")
        ocultar.agregar_hijo(NodoAST("Entidad", entidad.lexema))
        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de OCULTAR")
        return ocultar

    def _parsear_visible(self) -> NodoAST:
        visible = NodoAST("Visible")
        self._consumir()  # VISIBLE
        entidad = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba la entidad a mostrar después de 'VISIBLE'")
        visible.agregar_hijo(NodoAST("Entidad", entidad.lexema))
        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de VISIBLE")
        return visible

    def _parsear_invisible(self) -> NodoAST:
        invisible = NodoAST("Invisible")
        self._consumir()  # INVISIBLE
        entidad = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba la entidad a ocultar después de 'INVISIBLE'")
        invisible.agregar_hijo(NodoAST("Entidad", entidad.lexema))
        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de INVISIBLE")
        return invisible

    def _parsear_alternar(self) -> NodoAST:
        alternar = NodoAST("Alternar")
        self._consumir()  # ALTERNAR
        entidad = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba la entidad a alternar después de 'ALTERNAR'")
        alternar.agregar_hijo(NodoAST("Entidad", entidad.lexema))
        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de ALTERNAR")
        return alternar

    def _parsear_reproducir(self) -> NodoAST:
        reproducir = NodoAST("Reproducir")
        self._consumir()  # REPRODUCIR
        sonido = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba el sonido a reproducir después de 'REPRODUCIR'")
        reproducir.agregar_hijo(NodoAST("Sonido", sonido.lexema))
        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de REPRODUCIR")
        return reproducir

    def _parsear_detener(self) -> NodoAST:
        detener = NodoAST("Detener")
        self._consumir()  # DETENER
        sonido = self._esperar(TipoToken.IDENTIFICADOR, "Se esperaba el sonido a detener después de 'DETENER'")
        detener.agregar_hijo(NodoAST("Sonido", sonido.lexema))
        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de DETENER")
        return detener

    def _parsear_guardar(self) -> NodoAST:
        guardar = NodoAST("Guardar")
        self._consumir()  # GUARDAR
        self._esperar(TipoToken.PUNTO_COMA, "Se esperaba ';' al final de GUARDAR")
        return guardar

    # ==================== ESTRUCTURAS DE CONTROL ====================

    def _parsear_bloque_si(self) -> NodoAST:
        si = NodoAST("Si")
        self._consumir()  # SI

        condicion = NodoAST("Condicion")
        condicion.agregar_hijo(self._parsear_expresion())
        si.agregar_hijo(condicion)
        self._esperar(TipoToken.DOS_PUNTOS, "Se esperaba ':' después de la condición del SI")

        while self._actual().tipo not in (TipoToken.KW_SINO, TipoToken.KW_FIN, TipoToken.EOF):
            si.agregar_hijo(self._parsear_sentencia())

        # Cadena de ramas: 'SINO SI <expr> : ...' (else-if) y, opcionalmente,
        # un 'SINO : ...' final. Toda la cadena cierra con un único 'FIN'.
        while self._coincidir(TipoToken.KW_SINO):
            self._consumir()  # SINO
            if self._coincidir(TipoToken.KW_SI):
                self._consumir()  # SI
                rama = NodoAST("SinoSi")
                cond = NodoAST("Condicion")
                cond.agregar_hijo(self._parsear_expresion())
                rama.agregar_hijo(cond)
                self._esperar(TipoToken.DOS_PUNTOS, "Se esperaba ':' después de la condición de SINO SI")
                while self._actual().tipo not in (TipoToken.KW_SINO, TipoToken.KW_FIN, TipoToken.EOF):
                    rama.agregar_hijo(self._parsear_sentencia())
                si.agregar_hijo(rama)
            else:
                sino = NodoAST("Sino")
                self._esperar(TipoToken.DOS_PUNTOS, "Se esperaba ':' después de SINO")
                while self._actual().tipo not in (TipoToken.KW_FIN, TipoToken.EOF):
                    sino.agregar_hijo(self._parsear_sentencia())
                si.agregar_hijo(sino)
                break

        self._esperar(TipoToken.KW_FIN, "Se esperaba 'FIN' para cerrar SI")
        return si

    def _parsear_bloque_repetir(self) -> NodoAST:
        repetir = NodoAST("Repetir")
        self._consumir()  # REPETIR

        veces = self._esperar_entero("Se esperaba un número entero de repeticiones después de 'REPETIR'")
        repetir.agregar_hijo(NodoAST("Veces", veces.lexema))
        self._esperar(TipoToken.KW_VECES, "Se esperaba 'VECES' después del número de repeticiones")
        self._esperar(TipoToken.DOS_PUNTOS, "Se esperaba ':' después de VECES")

        while self._actual().tipo not in (TipoToken.KW_FIN, TipoToken.EOF):
            repetir.agregar_hijo(self._parsear_sentencia())

        self._esperar(TipoToken.KW_FIN, "Se esperaba 'FIN' para cerrar REPETIR")
        return repetir

    def _parsear_bloque_mientras(self) -> NodoAST:
        mientras = NodoAST("Mientras")
        self._consumir()  # MIENTRAS

        condicion = NodoAST("Condicion")
        condicion.agregar_hijo(self._parsear_expresion())
        mientras.agregar_hijo(condicion)
        self._esperar(TipoToken.DOS_PUNTOS, "Se esperaba ':' después de la condición del MIENTRAS")

        while self._actual().tipo not in (TipoToken.KW_FIN, TipoToken.EOF):
            mientras.agregar_hijo(self._parsear_sentencia())

        self._esperar(TipoToken.KW_FIN, "Se esperaba 'FIN' para cerrar MIENTRAS")
        return mientras

    # ==================== EXPRESIONES ====================

    def _parsear_expresion(self) -> NodoAST:
        return self._parsear_o()

    def _parsear_o(self) -> NodoAST:
        nodo = self._parsear_y()
        while self._coincidir(TipoToken.OP_O):
            operador = self._consumir()
            derecha = self._parsear_y()
            nodo = self._nodo_binario(operador.lexema, nodo, derecha)
        return nodo

    def _parsear_y(self) -> NodoAST:
        nodo = self._parsear_relacional()
        while self._coincidir(TipoToken.OP_Y):
            operador = self._consumir()
            derecha = self._parsear_relacional()
            nodo = self._nodo_binario(operador.lexema, nodo, derecha)
        return nodo

    def _parsear_relacional(self) -> NodoAST:
        nodo = self._parsear_suma()
        if self._actual().tipo in _COMPARACIONES:
            operador = self._consumir()
            derecha = self._parsear_suma()
            nodo = self._nodo_binario(operador.lexema, nodo, derecha)
        return nodo

    def _parsear_suma(self) -> NodoAST:
        nodo = self._parsear_mult()
        while self._actual().tipo in (TipoToken.OP_SUMA, TipoToken.OP_RESTA):
            operador = self._consumir()
            derecha = self._parsear_mult()
            nodo = self._nodo_binario(operador.lexema, nodo, derecha)
        return nodo

    def _parsear_mult(self) -> NodoAST:
        nodo = self._parsear_unario()
        while self._actual().tipo in (TipoToken.OP_MULT, TipoToken.OP_DIV):
            operador = self._consumir()
            derecha = self._parsear_unario()
            nodo = self._nodo_binario(operador.lexema, nodo, derecha)
        return nodo

    def _parsear_unario(self) -> NodoAST:
        if self._actual().tipo == TipoToken.OP_NO:
            self._consumir()
            nodo = NodoAST("Operacion", "NO")
            return nodo.agregar_hijo(self._parsear_unario())
        if self._actual().tipo == TipoToken.OP_RESTA:
            self._consumir()
            nodo = NodoAST("Operacion", "-")
            return nodo.agregar_hijo(self._parsear_unario())
        return self._parsear_primario()

    def _parsear_primario(self) -> NodoAST:
        tok = self._actual()

        if tok.tipo in _TIPOS_NUMERO:
            self._consumir()
            return NodoAST("Numero", tok.lexema)
        if tok.tipo == TipoToken.CADENA:
            self._consumir()
            return NodoAST("Cadena", tok.lexema)
        if tok.tipo == TipoToken.LIT_VERDADERO:
            self._consumir()
            return NodoAST("Verdadero")
        if tok.tipo == TipoToken.LIT_FALSO:
            self._consumir()
            return NodoAST("Falso")
        if tok.tipo == TipoToken.IDENTIFICADOR:
            self._consumir()
            return NodoAST("Identificador", tok.lexema)
        if tok.tipo == TipoToken.PARENTESIS_ABRE:
            self._consumir()
            expresion = self._parsear_expresion()
            self._esperar(TipoToken.PARENTESIS_CIERRA, "Se esperaba ')' para cerrar la expresión")
            return expresion

        self._reportar(f"Se esperaba una expresión, se encontró '{tok.lexema}'")
        return NodoAST("Error")

    # ==================== AYUDA ====================

    def _esperar_numero(self, mensaje: str) -> Token:
        tok = self._actual()
        if tok.tipo in _TIPOS_NUMERO:
            return self._consumir()
        self._reportar(mensaje, tok)
        return Token(TipoToken.NUMERO_ENTERO, "", tok.fila, tok.columna)

    def _esperar_entero(self, mensaje: str) -> Token:
        tok = self._actual()
        if tok.tipo == TipoToken.NUMERO_ENTERO:
            return self._consumir()
        self._reportar(mensaje, tok)
        return Token(TipoToken.NUMERO_ENTERO, "", tok.fila, tok.columna)

    def _nodo_binario(self, operador: str, izquierda: NodoAST, derecha: NodoAST) -> NodoAST:
        nodo = NodoAST("Operacion", operador)
        nodo.agregar_hijo(izquierda)
        nodo.agregar_hijo(derecha)
        return nodo
