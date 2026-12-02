"""Personal de salud: herencia y polimorfismo.

Medico, Enfermero y Obstetra heredan de PersonalSalud y sobrescriben
descripcion() y puede_recetar(). El sistema los usa a todos como
PersonalSalud sin preguntar por su tipo (polimorfismo dinámico).
"""

import re

from .excepciones import ErrorValidacion
from .persona import Persona


class PersonalSalud(Persona):
    """Clase base del personal. Sigue siendo abstracta (no define descripcion)."""

    CARGO = "Personal de salud"  # Atributo de clase: compartido por todos

    def __init__(self, nombres, apellidos, colegiatura):
        super().__init__(nombres, apellidos)
        colegiatura = str(colegiatura).strip()
        if not re.fullmatch(r"\d{5,6}", colegiatura):
            raise ErrorValidacion("La colegiatura debe tener 5 o 6 dígitos.")
        self.__colegiatura = colegiatura  # Atributo de instancia, privado

    @property
    def colegiatura(self):
        return self.__colegiatura

    @property
    def cargo(self):
        return self.CARGO

    def puede_recetar(self):
        """Por defecto el personal no receta; las hijas lo sobrescriben."""
        return False

    def a_diccionario(self):
        return {
            "cargo": self.cargo,
            "nombres": self.nombres,
            "apellidos": self.apellidos,
            "colegiatura": self.colegiatura,
        }


class Medico(PersonalSalud):
    CARGO = "Médico"

    def puede_recetar(self):  # Sobreescritura
        return True

    def descripcion(self):
        return f"Dr(a). {self.nombre_completo()} - atiende consultas y receta"


class Enfermero(PersonalSalud):
    CARGO = "Enfermero"

    def descripcion(self):
        return f"Lic. {self.nombre_completo()} - triaje y signos vitales"


class Obstetra(PersonalSalud):
    CARGO = "Obstetra"

    def puede_recetar(self):  # Sobreescritura
        return True

    def descripcion(self):
        return f"Obst. {self.nombre_completo()} - control prenatal"
