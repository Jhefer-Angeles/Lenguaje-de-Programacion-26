"""Patrón Factory: FabricaPersonal.

El resto del sistema pide un cargo ("Médico", "Obstetra"...) y la
fábrica decide qué clase crear. Si mañana se agrega un cargo nuevo,
basta con registrarlo, sin modificar el código existente (principio O).
"""

from .excepciones import ErrorValidacion
from .personal import Enfermero, Medico, Obstetra


class FabricaPersonal:
    _cargos = {  # Diccionario: nombre del cargo -> clase concreta
        Medico.CARGO: Medico,
        Enfermero.CARGO: Enfermero,
        Obstetra.CARGO: Obstetra,
    }

    @classmethod
    def cargos_disponibles(cls):
        return sorted(cls._cargos)

    @classmethod
    def registrar_cargo(cls, nombre, clase):
        cls._cargos[nombre] = clase

    @classmethod
    def crear(cls, cargo, nombres, apellidos, colegiatura):
        clase = cls._cargos.get(cargo)
        if clase is None:
            raise ErrorValidacion(f"Cargo no reconocido: {cargo}.")
        return clase(nombres, apellidos, colegiatura)
