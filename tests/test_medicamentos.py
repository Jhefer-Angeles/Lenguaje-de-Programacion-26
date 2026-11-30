"""20 pruebas de medicamentos: catálogo de 15, composición y control de stock."""

import pytest

from sistemarural.catalogo import MEDICAMENTOS_INICIALES
from sistemarural.excepciones import ErrorInventario, ErrorValidacion
from sistemarural.inventario import Inventario
from sistemarural.personal import Medico


@pytest.fixture
def inventario():
    inv = Inventario()
    inv.agregar_medicamento("M001", "Paracetamol 500 mg tableta", 50, 20)
    return inv


def test_catalogo_tiene_15_medicamentos():
    assert len(MEDICAMENTOS_INICIALES) == 15


def test_codigos_del_catalogo_no_se_repiten():
    codigos = [m[0] for m in MEDICAMENTOS_INICIALES]
    assert len(set(codigos)) == 15


def test_carga_inicial_del_catalogo(servicio):
    assert servicio.cargar_catalogo_inicial() == 15
    assert len(servicio.repositorio.inventario.medicamentos) == 15


def test_catalogo_no_se_carga_dos_veces(servicio):
    servicio.cargar_catalogo_inicial()
    assert servicio.cargar_catalogo_inicial() == 0
    assert len(servicio.repositorio.inventario.medicamentos) == 15


def test_catalogo_inicia_sin_alertas(servicio):
    servicio.cargar_catalogo_inicial()
    assert not any(m.en_alerta for m in servicio.repositorio.inventario.medicamentos)


def test_agregar_medicamento(inventario):
    assert inventario.obtener("m001").nombre == "Paracetamol 500 mg tableta"


def test_codigo_con_formato_invalido(inventario):
    with pytest.raises(ErrorValidacion, match="M001"):
        inventario.agregar_medicamento("X1", "Ibuprofeno", 10, 5)


def test_codigo_duplicado(inventario):
    with pytest.raises(ErrorValidacion, match="Ya existe"):
        inventario.agregar_medicamento("M001", "Otro", 10, 5)


def test_nombre_obligatorio(inventario):
    with pytest.raises(ErrorValidacion):
        inventario.agregar_medicamento("M002", "  ", 10, 5)


def test_stock_negativo(inventario):
    with pytest.raises(ErrorValidacion, match="negativo"):
        inventario.agregar_medicamento("M002", "Ibuprofeno", -1, 5)


def test_stock_no_numerico(inventario):
    with pytest.raises(ErrorValidacion, match="entero"):
        inventario.agregar_medicamento("M002", "Ibuprofeno", "diez", 5)


def test_descontar_reduce_el_stock(inventario):
    inventario.obtener("M001").descontar(10)
    assert inventario.obtener("M001").stock == 40


def test_stock_insuficiente(inventario):
    with pytest.raises(ErrorInventario, match="insuficiente"):
        inventario.obtener("M001").descontar(51)


def test_cantidad_cero_se_rechaza(inventario):
    with pytest.raises(ErrorValidacion, match="mayor que cero"):
        inventario.obtener("M001").descontar(0)


def test_alerta_cuando_llega_al_minimo(inventario):
    inventario.obtener("M001").descontar(30)
    assert inventario.obtener("M001").en_alerta


def test_reponer_aumenta_el_stock(inventario):
    inventario.obtener("M001").reponer(25)
    assert inventario.obtener("M001").stock == 75


def test_codigo_inexistente(inventario):
    with pytest.raises(ErrorInventario, match="No existe"):
        inventario.obtener("M099")


def test_enfermero_no_puede_dispensar(servicio, enfermero):
    servicio.cargar_catalogo_inicial()
    with pytest.raises(ErrorInventario, match="no está autorizado"):
        servicio.dispensar("M001", 2, "23456")


def test_obstetra_dispensa_y_descuenta(servicio):
    servicio.cargar_catalogo_inicial()
    servicio.registrar_personal("Obstetra", "Elena", "Cruz", "34567")
    servicio.dispensar("M007", 10, "34567")
    assert servicio.repositorio.inventario.obtener("M007").stock == 150


def test_lista_de_medicamentos_es_una_copia_inmutable(inventario):
    medicamentos = inventario.medicamentos
    assert isinstance(medicamentos, tuple)
    with pytest.raises(AttributeError):
        medicamentos.append(Medico)  # Una tupla no se puede modificar
