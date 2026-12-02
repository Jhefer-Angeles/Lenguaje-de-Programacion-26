"""20 pruebas de la pestaña Pacientes: encapsulamiento, validaciones y Ley N.° 29733."""

from datetime import datetime

import pytest

from conftest import FECHA_FUTURA
from sistemarural import reportes
from sistemarural.excepciones import ErrorValidacion
from sistemarural.formato import (autoformato_fecha, permite_celular, permite_dni,
                                  permite_nombre)
from sistemarural.paciente import Paciente


def nuevo(dni="11112222", fecha="10/05/1985", telefono="", consentimiento=True,
          nombres="Luis", apellidos="Rojas"):
    return Paciente(nombres, apellidos, dni, fecha, telefono, consentimiento)


def test_registro_correcto(paciente):
    assert paciente.nombre_completo() == "Ana Pérez Quispe"


def test_dni_se_muestra_enmascarado(paciente):
    assert paciente.dni == "******78"


def test_dni_coincide_con_el_hash(paciente):
    assert paciente.coincide_dni("12345678")


def test_dni_no_se_guarda_en_texto_plano(servicio, paciente):
    servicio.guardar()
    with open(servicio.repositorio.archivo, encoding="utf-8") as f:
        contenido = f.read()
    assert "12345678" not in contenido and paciente.dni_hash in contenido


def test_repr_no_muestra_el_dni_real(paciente):
    assert "12345678" not in repr(paciente)


def test_dni_corto_se_rechaza():
    with pytest.raises(ErrorValidacion, match="8 dígitos"):
        nuevo(dni="123")


def test_dni_solo_numeros_y_8_digitos():
    with pytest.raises(ErrorValidacion):
        nuevo(dni="1234567A")
    with pytest.raises(ErrorValidacion):
        nuevo(dni="123456789")
    # Al teclear: no deja escribir letras ni un noveno dígito
    assert permite_dni("12345678") and not permite_dni("1234567A")
    assert not permite_dni("123456789")


def test_fecha_con_formato_invalido():
    with pytest.raises(ErrorValidacion):
        nuevo(fecha="45/13/2020")


def test_fecha_de_nacimiento_futura():
    with pytest.raises(ErrorValidacion, match="futura"):
        nuevo(fecha=FECHA_FUTURA)


def test_sin_consentimiento_no_se_registra():
    with pytest.raises(ErrorValidacion, match="consentimiento"):
        nuevo(consentimiento=False)


def test_separador_automatico_en_fecha_de_nacimiento():
    assert autoformato_fecha("10051985") == "10/05/1985"
    assert autoformato_fecha("1005") == "10/05"


def test_nombres_solo_letras_y_maximo_50():
    with pytest.raises(ErrorValidacion, match="letras"):
        nuevo(apellidos="Rojas 2")
    with pytest.raises(ErrorValidacion, match="50"):
        nuevo(nombres="A" * 51)
    assert permite_nombre("María José") and not permite_nombre("María2")
    assert permite_nombre("A" * 50) and not permite_nombre("A" * 51)


def test_buscar_por_nombre_con_filter(servicio, paciente):
    servicio.registrar_paciente("María", "Quispe", "87654321", "15/06/2000", "", True)
    encontrados = reportes.buscar_pacientes(servicio.repositorio.pacientes, "maría")
    assert [p.nombres for p in encontrados] == ["María"]


def test_setter_no_cambia_telefono_invalido(paciente):
    with pytest.raises(ErrorValidacion):
        paciente.telefono = "12ab"
    assert paciente.telefono == "987654321"


def test_celular_empieza_con_9_y_tiene_9_digitos():
    with pytest.raises(ErrorValidacion, match="empezar con 9"):
        nuevo(telefono="812345678")
    with pytest.raises(ErrorValidacion):
        nuevo(telefono="98765432")
    # Al teclear: el primer dígito debe ser 9, solo números y máximo 9
    assert permite_celular("9") and not permite_celular("8")
    assert not permite_celular("98a") and not permite_celular("9876543210")


def test_edad_calculada(paciente):
    hoy = datetime.now()
    assert paciente.edad == hoy.year - 1990 - ((hoy.month, hoy.day) < (1, 1))


def test_paciente_duplicado(servicio, paciente):
    with pytest.raises(ErrorValidacion, match="ya está registrado"):
        servicio.registrar_paciente("Otra", "Persona", "12345678", "02/02/1992", "", True)


def test_buscar_dni_inexistente(servicio, paciente):
    with pytest.raises(ErrorValidacion, match="No se encontró"):
        servicio.obtener_paciente("99999999")


def test_actualizar_telefono_desde_el_servicio(servicio, paciente):
    servicio.actualizar_telefono("12345678", "912345678")
    assert paciente.telefono == "912345678"


def test_eliminar_paciente_sin_citas(servicio, paciente):
    servicio.eliminar_paciente(paciente)
    assert servicio.repositorio.pacientes == []
