"""Clase Paciente con tratamiento seguro de datos personales (Ley N.° 29733)."""

import hashlib
import re
from datetime import datetime

from .excepciones import ErrorValidacion
from .persona import Persona


def proteger_dni(dni):
    """Devuelve el hash SHA-256 del DNI (no es reversible).

    El DNI real nunca se guarda en texto plano: solo este resumen.
    """
    return hashlib.sha256(dni.strip().encode("utf-8")).hexdigest()


def enmascarar_dni(dni):
    """Muestra solo los 2 últimos dígitos: 12345678 -> ******78."""
    return "*" * 6 + dni.strip()[-2:]


class Paciente(Persona):
    """Paciente del establecimiento. Hereda nombres y apellidos de Persona."""

    def __init__(self, nombres, apellidos, dni, fecha_nacimiento,
                 telefono="", consentimiento=False):
        super().__init__(nombres, apellidos)  # Reutiliza la validación del padre
        if not consentimiento:
            raise ErrorValidacion(
                "Se requiere el consentimiento del paciente (Ley N.° 29733)."
            )
        dni = str(dni).strip()
        if not re.fullmatch(r"[0-9]{8}", dni):
            raise ErrorValidacion("El DNI debe tener exactamente 8 dígitos numéricos.")

        self.__dni_hash = proteger_dni(dni)
        self.__dni_visible = enmascarar_dni(dni)
        self.__fecha_nacimiento = self._validar_fecha(fecha_nacimiento)
        self.telefono = telefono
        self.__consentimiento = True

    @staticmethod
    def _validar_fecha(texto):
        try:
            fecha = datetime.strptime(str(texto).strip(), "%d/%m/%Y")
        except ValueError:
            raise ErrorValidacion("La fecha de nacimiento debe ser DD/MM/AAAA.")
        if fecha > datetime.now():
            raise ErrorValidacion("La fecha de nacimiento no puede ser futura.")
        return fecha

    # ----- Getters (solo lectura): el DNI real no se puede consultar -----
    @property
    def dni(self):
        return self.__dni_visible

    @property
    def dni_hash(self):
        return self.__dni_hash

    @property
    def fecha_nacimiento(self):
        return self.__fecha_nacimiento.strftime("%d/%m/%Y")

    @property
    def consentimiento(self):
        return self.__consentimiento

    @property
    def edad(self):
        hoy = datetime.now()
        nac = self.__fecha_nacimiento
        return hoy.year - nac.year - ((hoy.month, hoy.day) < (nac.month, nac.day))

    # ----- Getter y setter con validación -----
    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, valor):
        valor = str(valor).strip()
        if valor and not re.fullmatch(r"9[0-9]{8}", valor):
            raise ErrorValidacion("El celular debe tener 9 dígitos numéricos y empezar con 9.")
        self.__telefono = valor

    def coincide_dni(self, dni):
        """Compara el hash del DNI ingresado con el guardado."""
        return self.__dni_hash == proteger_dni(str(dni))

    def descripcion(self):  # Sobreescritura del método abstracto
        return f"Paciente {self.nombre_completo()}, {self.edad} años"

    def __repr__(self):
        # Nunca muestra el DNI real, ni siquiera en mensajes de depuración
        return f"Paciente({self.nombre_completo()}, DNI {self.dni})"

    # ----- Persistencia: solo se guardan el hash y el DNI enmascarado -----
    def a_diccionario(self):
        return {
            "nombres": self.nombres,
            "apellidos": self.apellidos,
            "dni_hash": self.__dni_hash,
            "dni_visible": self.__dni_visible,
            "fecha_nacimiento": self.fecha_nacimiento,
            "telefono": self.telefono,
            "consentimiento": self.__consentimiento,
        }

    @classmethod
    def desde_diccionario(cls, datos):
        paciente = cls.__new__(cls)  # Crea el objeto sin pedir el DNI real
        paciente.nombres = datos["nombres"]
        paciente.apellidos = datos["apellidos"]
        paciente.__dni_hash = datos["dni_hash"]
        paciente.__dni_visible = datos["dni_visible"]
        paciente.__fecha_nacimiento = datetime.strptime(
            datos["fecha_nacimiento"], "%d/%m/%Y")
        paciente.telefono = datos.get("telefono", "")
        paciente.__consentimiento = datos.get("consentimiento", True)
        return paciente
