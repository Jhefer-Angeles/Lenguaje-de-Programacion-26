"""20 pruebas de la pestaña Reportes: map, filter, reduce, lambdas y Singleton."""

from datetime import date, datetime

import pytest

from conftest import FECHA_FUTURA
from sistemarural import reportes
from sistemarural.excepciones import ErrorValidacion
from sistemarural.repositorio import Repositorio


@pytest.fixture
def datos(servicio, paciente):
    """Tres pacientes, tres citas (atendida, programada, cancelada) y dos medicamentos."""
    servicio.registrar_paciente("María", "Quispe", "87654321", "15/06/2000", "", True)
    servicio.registrar_paciente("Juan", "Llanos", "41236587", "05/08/1972", "", True)
    c1 = servicio.registrar_cita("12345678", FECHA_FUTURA, "08:00", "medicina general",
                                 periodo="AM")
    servicio.registrar_cita("87654321", FECHA_FUTURA, "07:30", "obstetricia", periodo="AM")
    c3 = servicio.registrar_cita("41236587", FECHA_FUTURA, "09:00", "medicina general",
                                 periodo="AM")
    servicio.atender_cita(c1)
    servicio.cancelar_cita(c3)
    servicio.registrar_medicamento("M001", "Paracetamol", 50, 20)
    servicio.registrar_medicamento("M002", "Amoxicilina", 10, 20)
    return servicio.repositorio


def resumen(repo):
    return reportes.generar_resumen(repo.pacientes, repo.citas, repo.inventario.medicamentos)


# ------------------------------ filter + lambda -----------------------------
def test_filter_citas_programadas(datos):
    assert len(reportes.filtrar_por_estado(datos.citas, "Programada")) == 1


def test_filter_citas_canceladas(datos):
    assert len(reportes.filtrar_por_estado(datos.citas, "Cancelada")) == 1


def test_filter_no_modifica_la_lista_original(datos):
    antes = list(datos.citas)
    reportes.filtrar_por_estado(datos.citas, "Atendida")
    assert datos.citas == antes  # Función pura: sin efectos secundarios


# ---------------------------------- reduce ----------------------------------
def test_reduce_cuenta_atendidas(datos):
    assert reportes.contar_atendidas(datos.citas) == 1


def test_reduce_sin_citas_devuelve_cero():
    assert reportes.contar_atendidas([]) == 0


def test_edad_promedio(datos):
    esperado = round(sum(p.edad for p in datos.pacientes) / 3, 1)
    assert reportes.edad_promedio(datos.pacientes) == esperado


def test_edad_promedio_sin_pacientes():
    assert reportes.edad_promedio([]) == 0.0


# ------------------------------------ map ------------------------------------
def test_map_resumen_de_inventario(datos):
    filas = reportes.resumen_inventario(datos.inventario.medicamentos)
    assert filas == [("M001", "Paracetamol", 50, "OK"), ("M002", "Amoxicilina", 10, "REPONER")]


def test_map_inventario_vacio():
    assert reportes.resumen_inventario(()) == []


# ------------------- list comprehension y conjunto (set) ---------------------
def test_list_comprehension_por_reponer(datos):
    assert reportes.medicamentos_por_reponer(datos.inventario.medicamentos) == ["Amoxicilina"]


def test_especialidades_sin_repetir(datos):
    assert reportes.especialidades_atendidas(datos.citas) == ["Medicina general", "Obstetricia"]


# ------------------------------ cola de atención -----------------------------
def test_cola_de_atencion_en_orden_de_hora(datos):
    cola = reportes.cola_de_atencion(datos.citas, date(2099, 12, 15))
    assert cola.popleft().paciente.nombres == "María"


def test_cola_excluye_atendidas_y_canceladas(datos):
    assert len(reportes.cola_de_atencion(datos.citas, date(2099, 12, 15))) == 1


def test_cola_vacia_en_otro_dia(datos):
    assert len(reportes.cola_de_atencion(datos.citas, date(2099, 12, 16))) == 0


# ------------------------------ resumen (pipeline) ---------------------------
def test_resumen_cuenta_todo(datos):
    r = resumen(datos)
    assert (r.pacientes, r.citas_totales, r.programadas, r.atendidas, r.canceladas) == (3, 3, 1, 1, 1)


def test_resumen_es_inmutable(datos):
    with pytest.raises(AttributeError):
        resumen(datos).atendidas = 99


def test_resumen_no_contiene_datos_personales(datos):
    texto = str(resumen(datos))
    assert "12345678" not in texto and "Pérez" not in texto


def test_fecha_del_reporte_en_espanol_y_12_horas():
    assert (reportes.formatear_fecha(datetime(2026, 12, 7, 15, 30))
            == "lunes 07 de diciembre de 2026, 03:30 p. m.")


# --------------------------- Singleton y archivo -----------------------------
def test_singleton_todas_las_pestanas_usan_el_mismo_repositorio():
    assert Repositorio() is Repositorio()


def test_archivo_danado_muestra_error(servicio):
    with open(servicio.repositorio.archivo, "w", encoding="utf-8") as f:
        f.write("{ esto no es json")
    with pytest.raises(ErrorValidacion, match="dañado"):
        servicio.repositorio.cargar()
