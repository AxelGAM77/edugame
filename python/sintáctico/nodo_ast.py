"""Nodo del árbol de sintaxis.

Cada nodo tiene un *tipo* (por ejemplo ``"Programa"``, ``"Asignacion"``,
``"Operacion"``), un *valor* opcional (un lexema) y una lista de hijos.
"""

from typing import List, Optional


class NodoAST:
    def __init__(self, tipo: str, valor: Optional[str] = None):
        self.tipo = tipo
        self.valor = valor
        self.hijos: List["NodoAST"] = []

    def agregar_hijo(self, hijo: "NodoAST") -> "NodoAST":
        """Agrega un hijo y devuelve ``self`` para permitir encadenar."""
        self.hijos.append(hijo)
        return self

    def es_hoja(self) -> bool:
        return not self.hijos

    def to_string_tree(self, prefijo: str = "", es_ultimo: bool = True) -> str:
        """Representación textual en forma de árbol (caracteres Unicode)."""
        rama = "└── " if es_ultimo else "├── "
        etiqueta = self.tipo if self.valor is None else f"{self.tipo}: {self.valor}"
        lineas = [prefijo + rama + etiqueta]

        for i, hijo in enumerate(self.hijos):
            ultimo = i == len(self.hijos) - 1
            nuevo_prefijo = prefijo + ("    " if es_ultimo else "│   ")
            lineas.append(hijo.to_string_tree(nuevo_prefijo, ultimo))

        return "\n".join(lineas)

    def __str__(self) -> str:
        return self.to_string_tree()

    def __repr__(self) -> str:
        return f"NodoAST({self.tipo!r}, {self.valor!r}, {len(self.hijos)} hijos)"
