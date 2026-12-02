"""Clase abstracta Persona: base de Paciente y PersonalSalud (herencia)."""

import re
from abc import ABC, abstractmethod

from .excepciones import ErrorValidacion
from .formato import LETRAS, MAX_NOMBRE

# Solo letras (con tildes y ñ) y espacios
PATRON_NOMBRE = f"[{LETRAS} ]+"


class Persona(ABC):
    """Datos comunes a toda persona del establecimiento.

    Es abstracta: no se crean objetos Persona, solo de sus clases hijas.
    """

    def __init__(self, nombres, apellidos):
        # Los setters validan los datos desde el constructor
        self.nombres = nombres
        self.apellidos = apellidos

    # ----- Encapsulamiento: atributos privados con getters y setters -----
    @property
    def nombres(self):
        return self.__nombres

    @nombres.setter
    def nombres(self, valor):
        self.__nombres = self._validar_texto(valor, "Los nombres")

    @property
    def apellidos(self):
        return self.__apellidos

    @apellidos.setter
    def apellidos(self, valor):
        self.__apellidos = self._validar_texto(valor, "Los apellidos")

    @staticmethod
    def _validar_texto(valor, campo):
        """Valida que no esté vacío, tenga solo letras y espacios y máximo 50 caracteres."""
        valor = " ".join(str(valor).split())
        if not valor:
            raise ErrorValidacion(f"{campo} son obligatorios.")
        if not re.fullmatch(PATRON_NOMBRE, valor):
            raise ErrorValidacion(f"{campo} solo deben contener letras y espacios.")
        if len(valor) > MAX_NOMBRE:
            raise ErrorValidacion(f"{campo} no deben pasar de {MAX_NOMBRE} caracteres.")
        return valor.title()

    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"

    @abstractmethod
    def descripcion(self):
        """Cada clase hija describe a la persona a su manera (polimorfismo)."""
