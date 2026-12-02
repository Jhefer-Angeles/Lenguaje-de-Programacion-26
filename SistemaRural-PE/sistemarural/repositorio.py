"""Patrón Singleton: Repositorio.

Existe una sola instancia que guarda las colecciones del sistema y las
persiste en un archivo JSON local (el establecimiento no tiene internet
estable). Así todas las pantallas trabajan sobre los mismos datos.
"""

import json
import os

from .cita import Cita
from .excepciones import ErrorValidacion
from .fabrica import FabricaPersonal
from .inventario import Inventario
from .paciente import Paciente


class Repositorio:
    _instancia = None
    # El archivo se guarda en la carpeta del proyecto (excluido de Git)
    archivo = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "datos_sistemarural.json")

    def __new__(cls):
        if cls._instancia is None:  # Solo se crea la primera vez
            cls._instancia = super().__new__(cls)
            cls._instancia.pacientes = []        # Lista de Paciente
            cls._instancia.personal = []         # Lista de PersonalSalud
            cls._instancia.citas = []            # Lista de Cita
            cls._instancia.inventario = Inventario()  # Composición
        return cls._instancia

    def limpiar(self):
        self.pacientes.clear()
        self.personal.clear()
        self.citas.clear()
        self.inventario.limpiar()

    def ordenar_citas(self):
        """Ordena las citas por fecha y hora (de la más próxima a la más lejana)."""
        self.citas.sort(key=lambda cita: cita.fecha_hora)

    def guardar(self):
        datos = {
            "pacientes": [p.a_diccionario() for p in self.pacientes],
            "personal": [p.a_diccionario() for p in self.personal],
            "citas": [c.a_diccionario() for c in self.citas],
            "medicamentos": [m.a_diccionario() for m in self.inventario.medicamentos],
        }
        with open(self.archivo, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)

    def cargar(self):
        if not os.path.exists(self.archivo):
            return
        try:
            with open(self.archivo, "r", encoding="utf-8") as f:
                datos = json.load(f)
        except (json.JSONDecodeError, OSError):
            raise ErrorValidacion("El archivo de datos está dañado o no se puede leer.")

        self.limpiar()
        for d in datos.get("pacientes", []):
            self.pacientes.append(Paciente.desde_diccionario(d))
        for d in datos.get("personal", []):
            self.personal.append(FabricaPersonal.crear(
                d["cargo"], d["nombres"], d["apellidos"], d["colegiatura"]))
        for d in datos.get("medicamentos", []):
            self.inventario.agregar_medicamento(
                d["codigo"], d["nombre"], d["stock"], d["stock_minimo"])

        # Diccionarios para enlazar cada cita con su paciente y profesional
        por_hash = {p.dni_hash: p for p in self.pacientes}
        por_colegiatura = {p.colegiatura: p for p in self.personal}
        for d in datos.get("citas", []):
            paciente = por_hash.get(d["dni_hash"])
            if paciente:
                profesional = por_colegiatura.get(d.get("colegiatura"))
                self.citas.append(Cita.desde_diccionario(d, paciente, profesional))
        self.ordenar_citas()
