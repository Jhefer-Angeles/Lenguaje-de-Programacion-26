"""Punto de entrada de SistemaRural-PE.

Uso:
    python main.py          -> abre la interfaz gráfica
    python -m pytest -v     -> ejecuta las pruebas automatizadas
"""

import tkinter as tk

from sistemarural.gui import Aplicacion
from sistemarural.repositorio import Repositorio
from sistemarural.servicio import ServicioSalud


def main():
    ventana = tk.Tk()
    Aplicacion(ventana, ServicioSalud(Repositorio()))
    ventana.mainloop()  # Bucle de eventos: espera las acciones del usuario


if __name__ == "__main__":
    main()
