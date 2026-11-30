"""Funciones puras de formato para la interfaz.

Se usan mientras el usuario escribe: colocan automáticamente los
separadores de la fecha (/) y de la hora (:).
"""

import re

PERIODOS = ("AM", "PM")


def solo_digitos(texto, maximo):
    return re.sub(r"\D", "", str(texto))[:maximo]


def autoformato_fecha(texto):
    """'07122026' -> '07/12/2026'. Inserta las barras solo."""
    d = solo_digitos(texto, 8)
    if len(d) <= 2:
        return d
    if len(d) <= 4:
        return f"{d[:2]}/{d[2:]}"
    return f"{d[:2]}/{d[2:4]}/{d[4:]}"


def autoformato_hora(texto):
    """'0930' -> '09:30'. Inserta los dos puntos solo."""
    d = solo_digitos(texto, 4)
    if len(d) <= 2:
        return d
    return f"{d[:2]}:{d[2:]}"


def normalizar_hora_12(hora, periodo=None):
    """Une la hora y el periodo: ('9:30', 'pm') -> '09:30 PM'.

    También acepta la hora con el periodo incluido: '09:30-AM' o '9:30 am'.
    """
    texto = str(hora).strip().upper().replace("-", " ").replace(".", "")
    if periodo:
        texto = f"{texto} {str(periodo).strip().upper().replace('.', '')}"
    texto = " ".join(texto.split())
    coincidencia = re.fullmatch(r"(\d{1,2}):(\d{2}) ?(AM|PM)", texto)
    if not coincidencia:
        return None
    hh, mm, p = coincidencia.groups()
    return f"{int(hh):02d}:{mm} {p}"


def hora_12(fecha_hora):
    """datetime -> '09:30 a. m.' (formato peruano de 12 horas)."""
    sufijo = "a. m." if fecha_hora.hour < 12 else "p. m."
    hora = fecha_hora.hour % 12 or 12
    return f"{hora:02d}:{fecha_hora:%M} {sufijo}"
