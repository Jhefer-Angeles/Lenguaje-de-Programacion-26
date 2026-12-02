"""Funciones puras de formato para la interfaz.

Se usan mientras el usuario escribe: colocan automáticamente los
separadores de la fecha (/) y de la hora (:).
"""

import re

PERIODOS = ("AM", "PM")
MAX_NOMBRE = 50  # Máximo de caracteres en nombres y apellidos
LETRAS = "A-Za-zÁÉÍÓÚáéíóúÑñÜü"


# ----- Filtros de teclado: deciden si el texto escrito se acepta -----
def permite_dni(texto):
    """Solo números y como máximo 8 dígitos."""
    return re.fullmatch(r"[0-9]{0,8}", texto) is not None


def permite_celular(texto):
    """Solo números, empieza con 9 y como máximo 9 dígitos."""
    return re.fullmatch(r"(9[0-9]{0,8})?", texto) is not None


def permite_numero(texto):
    """Solo números enteros (stock y cantidad), como máximo 6 dígitos."""
    return re.fullmatch(r"[0-9]{0,6}", texto) is not None


def permite_codigo(texto):
    """Código de medicamento: letra M seguida de hasta 3 dígitos (M001)."""
    return re.fullmatch(r"([Mm][0-9]{0,3})?", texto) is not None


def permite_nombre(texto):
    """Solo letras y espacios, como máximo 50 caracteres."""
    return re.fullmatch(f"[{LETRAS} ]{{0,{MAX_NOMBRE}}}", texto) is not None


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
