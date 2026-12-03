"""Clase Cita: asociación con Paciente (1 a 0..*) y PersonalSalud (0..1)."""

from datetime import datetime

from .excepciones import ErrorValidacion
from .formato import normalizar_hora_12
from .paciente import Paciente
from .personal import PersonalSalud

class Cita:
    PROGRAMADA = "Programada"
    ATENDIDA = "Atendida"
    CANCELADA = "Cancelada"
    ESTADOS = (PROGRAMADA, ATENDIDA, CANCELADA)  # Tupla: no se puede modificar

    def __init__(self, paciente, fecha, hora, especialidad, profesional=None,
                 periodo=None):
        if not isinstance(paciente, Paciente):
            raise ErrorValidacion("Debe indicar un paciente registrado.")
        if profesional is not None and not isinstance(profesional, PersonalSalud):
            raise ErrorValidacion("El profesional no es válido.")
        # Hora en formato de 12 horas con AM o PM (ej. 09:30 AM)
        hora_texto = normalizar_hora_12(hora, periodo)
        if hora_texto is None:
            raise ErrorValidacion("Use la hora HH:MM y elija AM o PM.")
        try:
            fecha_hora = datetime.strptime(
                f"{str(fecha).strip()} {hora_texto}", "%d/%m/%Y %I:%M %p")
        except ValueError:
            raise ErrorValidacion("Use fecha DD/MM/AAAA y una hora válida (01:00 a 12:59).")
        if fecha_hora < datetime.now():
            raise ErrorValidacion("La cita no puede programarse en el pasado.")
        if not str(especialidad).strip():
            raise ErrorValidacion("La especialidad es obligatoria.")

        self.__paciente = paciente
        self.__profesional = profesional
        self.__fecha_hora = fecha_hora
        self.__especialidad = str(especialidad).strip().capitalize()
        self.__estado = Cita.PROGRAMADA

    # ----- Getters -----
    @property
    def paciente(self):
        return self.__paciente

    @property
    def profesional(self):
        return self.__profesional

    @property
    def fecha_hora(self):
        return self.__fecha_hora

    @property
    def especialidad(self):
        return self.__especialidad

    @property
    def estado(self):
        return self.__estado

    # ----- El estado solo cambia con reglas (no hay setter libre) -----
    def atender(self):
        self._cambiar_estado(Cita.ATENDIDA)

    def cancelar(self):
        self._cambiar_estado(Cita.CANCELADA)

    def _cambiar_estado(self, nuevo):
        if self.__estado != Cita.PROGRAMADA:
            raise ErrorValidacion(
                f"La cita ya está {self.__estado.lower()}; no se puede cambiar.")
        self.__estado = nuevo

    def a_diccionario(self):
        return {
            "dni_hash": self.__paciente.dni_hash,
            "colegiatura": self.__profesional.colegiatura if self.__profesional else None,
            "fecha_hora": self.__fecha_hora.strftime("%d/%m/%Y %H:%M"),
            "especialidad": self.__especialidad,
            "estado": self.__estado,
        }

    @classmethod
    def desde_diccionario(cls, datos, paciente, profesional=None):
        """Reconstruye una cita guardada (puede ser de una fecha ya pasada)."""
        cita = cls.__new__(cls)
        cita.__paciente = paciente
        cita.__profesional = profesional
        cita.__fecha_hora = datetime.strptime(datos["fecha_hora"], "%d/%m/%Y %H:%M")
        cita.__especialidad = datos["especialidad"]
        cita.__estado = datos["estado"]
        return cita

