"""Punto de entrada de la aplicación."""


def main() -> None:
    try:
        import tkinter as tk
    except ImportError as ex:
        raise SystemExit(
            "No se pudo importar Tkinter. En Debian/Ubuntu instálalo con:\n"
            "    sudo apt install python3-tk"
        ) from ex

    from léxico.interfaz import InterfazAnalizador

    root = tk.Tk()
    InterfazAnalizador(root)
    root.mainloop()


if __name__ == "__main__":
    main()
