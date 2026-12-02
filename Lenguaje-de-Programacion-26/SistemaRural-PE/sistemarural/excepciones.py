"""Excepciones propias del sistema.

Se usan excepciones con nombre propio para que la interfaz pueda
distinguir un dato mal ingresado (aviso al usuario) de un fallo
inesperado del programa (error).
"""


class ErrorSistemaRural(Exception):
    """Clase base de todas las excepciones del sistema."""


class ErrorValidacion(ErrorSistemaRural):
    """Un dato ingresado no cumple las reglas del sistema."""


class ErrorInventario(ErrorSistemaRural):
    """Una operación de inventario no es posible (stock o permisos)."""
