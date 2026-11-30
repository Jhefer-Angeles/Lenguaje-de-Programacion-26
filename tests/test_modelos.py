"""Pruebas de las clases del dominio (POO)."""

from datetime import datetime

import pytest

from sistemarural.excepciones import ErrorInventario, ErrorValidacion
from sistemarural.inventario import Inventario
from sistemarural.paciente import Paciente
from sistemarural.personal import Enfermero, Medico, Obstetra


def test_registro_paciente_y_dni_enmascarado(paciente):
    assert paciente.nombre_completo() == "Ana Pérez Quispe"
    assert paciente.dni == "******78"
    assert paciente.coincide_dni("12345678")
    assert "12345678" not in repr(paciente)


@pytest.mark.parametrize("dni, fecha", [
    ("123", "01/01/1990"),          # DNI corto
    ("1234567A", "01/01/1990"),     # DNI con letras
    ("12345678", "45/13/2020"),     # Fecha inexistente
    ("12345678", "01/01/2999"),     # Fecha futura
])
def test_datos_invalidos_se_rechazan(dni, fecha):
    with pytest.raises(ErrorValidacion):
        Paciente("Luis", "Rojas", dni, fecha, "", True)


def test_paciente_requiere_consentimiento():
    with pytest.raises(ErrorValidacion, match="consentimiento"):
        Paciente("Luis", "Rojas", "11112222", "10/05/1985", "", False)


def test_setter_valida_telefono(paciente):
    with pytest.raises(ErrorValidacion):
        paciente.telefono = "12ab"
    assert paciente.telefono == "987654321"  # El valor anterior no cambió


def test_edad_calculada(paciente):
    hoy = datetime.now()
    assert paciente.edad == hoy.year - 1990 - ((hoy.month, hoy.day) < (1, 1))


def test_polimorfismo_personal():
    personal = [Medico("Carlos", "Díaz", "12345"),
                Enfermero("Rosa", "Mendoza", "23456"),
                Obstetra("Elena", "Cruz", "34567")]
    permisos = [p.puede_recetar() for p in personal]
    assert permisos == [True, False, True]
    assert all(p.descripcion() for p in personal)


def test_inventario_composicion_y_stock():
    inventario = Inventario()
    inventario.agregar_medicamento("M001", "paracetamol", 50, 20)
    medico = Medico("Carlos", "Díaz", "12345")
    inventario.dispensar("M001", 35, medico)
    assert inventario.obtener("M001").stock == 15
    assert inventario.obtener("M001").en_alerta
    with pytest.raises(ErrorInventario, match="insuficiente"):
        inventario.dispensar("M001", 100, medico)


def test_enfermero_no_puede_dispensar():
    inventario = Inventario()
    inventario.agregar_medicamento("M002", "ibuprofeno", 30, 10)
    with pytest.raises(ErrorInventario, match="no está autorizado"):
        inventario.dispensar("M002", 1, Enfermero("Rosa", "Mendoza", "23456"))
