"""Reportes con paradigma FUNCIONAL.

Todas son funciones puras: reciben colecciones, no las modifican y
devuelven un resultado nuevo. Se usan map, filter, reduce, lambdas,
list comprehensions y una tupla con nombre (inmutable) para el resumen.
Los reportes no contienen DNI ni teléfonos: solo cifras agregadas.
"""

from collections import deque
from functools import reduce
from typing import NamedTuple

from .formato import hora_12

MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre")
DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")


class ResumenAtencion(NamedTuple):
    """Resultado inmutable del reporte: no se puede cambiar una vez creado."""
    pacientes: int
    citas_totales: int
    programadas: int
    atendidas: int
    canceladas: int
    edad_promedio: float
    especialidades: tuple
    por_reponer: tuple


def formatear_fecha(fecha_hora):
    """Fecha en español y 12 horas: 'lunes 07 de diciembre de 2026, 09:30 a. m.'."""
    return (f"{DIAS[fecha_hora.weekday()]} {fecha_hora:%d} de "
            f"{MESES[fecha_hora.month - 1]} de {fecha_hora:%Y}, {hora_12(fecha_hora)}")


# ----- filter + lambda -----
def filtrar_por_estado(citas, estado):
    return list(filter(lambda c: c.estado == estado, citas))


def buscar_pacientes(pacientes, texto):
    texto = texto.strip().lower()
    return list(filter(lambda p: texto in p.nombre_completo().lower(), pacientes))


# ----- reduce -----
def contar_atendidas(citas):
    return reduce(lambda total, c: total + (1 if c.estado == "Atendida" else 0),
                  citas, 0)


def edad_promedio(pacientes):
    if not pacientes:
        return 0.0
    suma = reduce(lambda total, edad: total + edad, map(lambda p: p.edad, pacientes), 0)
    return round(suma / len(pacientes), 1)


# ----- map -----
def resumen_inventario(medicamentos):
    """Transforma cada medicamento en una fila de texto para mostrar."""
    return list(map(
        lambda m: (m.codigo, m.nombre, m.stock, "REPONER" if m.en_alerta else "OK"),
        medicamentos))


# ----- list comprehension y set comprehension -----
def medicamentos_por_reponer(medicamentos):
    return [m.nombre for m in medicamentos if m.en_alerta]


def especialidades_atendidas(citas):
    return sorted({c.especialidad for c in citas})  # Conjunto: sin repetidos


# ----- Cola (FIFO): orden de llamada de los pacientes de un día -----
def cola_de_atencion(citas, fecha):
    del_dia = filter(lambda c: c.estado == "Programada"
                     and c.fecha_hora.date() == fecha, citas)
    return deque(sorted(del_dia, key=lambda c: c.fecha_hora))


# ----- Pipeline funcional: combina las funciones anteriores -----
def generar_resumen(pacientes, citas, medicamentos):
    return ResumenAtencion(
        pacientes=len(pacientes),
        citas_totales=len(citas),
        programadas=len(filtrar_por_estado(citas, "Programada")),
        atendidas=contar_atendidas(citas),
        canceladas=len(filtrar_por_estado(citas, "Cancelada")),
        edad_promedio=edad_promedio(pacientes),
        especialidades=tuple(especialidades_atendidas(citas)),
        por_reponer=tuple(medicamentos_por_reponer(medicamentos)),
    )
