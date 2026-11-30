"""20 pruebas de patrones (Singleton, Factory), persistencia, reportes y formato."""

from datetime import date, datetime

import pytest

from conftest import FECHA_FUTURA
from sistemarural import reportes
from sistemarural.excepciones import ErrorValidacion
from sistemarural.fabrica import FabricaPersonal
from sistemarural.formato import autoformato_fecha, autoformato_hora
from sistemarural.personal import Medico, Obstetra, PersonalSalud
from sistemarural.repositorio import Repositorio


@pytest.fixture
def datos(servicio, paciente):
    """Dos pacientes, dos citas (una atendida) y dos medicamentos."""
    servicio.registrar_paciente("María", "Quispe", "87654321", "15/06/2000", "", True)
    c1 = servicio.registrar_cita("12345678", FECHA_FUTURA, "08:00", "medicina general",
                                 periodo="AM")
    servicio.registrar_cita("87654321", FECHA_FUTURA, "07:30", "obstetricia", periodo="AM")
    servicio.atender_cita(c1)
    servicio.registrar_medicamento("M001", "Paracetamol", 50, 20)
    servicio.registrar_medicamento("M002", "Amoxicilina", 10, 20)
    return servicio.repositorio


# ------------------------------ Patrones ---------------------------------
def test_singleton_una_sola_instancia():
    assert Repositorio() is Repositorio()


def test_factory_crea_medico():
    assert isinstance(FabricaPersonal.crear("Médico", "Carlos", "Díaz", "12345"), Medico)


def test_factory_crea_obstetra():
    assert isinstance(FabricaPersonal.crear("Obstetra", "Elena", "Cruz", "34567"), Obstetra)


def test_factory_rechaza_cargo_desconocido():
    with pytest.raises(ErrorValidacion, match="Cargo no reconocido"):
        FabricaPersonal.crear("Astronauta", "Juan", "Soto", "99999")


def test_factory_extensible_sin_modificar_codigo():
    class Tecnico(PersonalSalud):
        CARGO = "Técnico"

        def descripcion(self):
            return "Técnico de farmacia"

    FabricaPersonal.registrar_cargo("Técnico", Tecnico)
    try:
        assert isinstance(FabricaPersonal.crear("Técnico", "Ana", "Vega", "45678"), Tecnico)
    finally:
        FabricaPersonal._cargos.pop("Técnico")


def test_cargos_disponibles():
    assert FabricaPersonal.cargos_disponibles() == ["Enfermero", "Médico", "Obstetra"]


# ----------------------------- Persistencia -------------------------------
def test_dni_no_se_guarda_en_texto_plano(servicio, paciente):
    servicio.guardar()
    with open(servicio.repositorio.archivo, encoding="utf-8") as f:
        contenido = f.read()
    assert "12345678" not in contenido and paciente.dni_hash in contenido


def test_guardar_y_cargar_datos(servicio, paciente, medico):
    servicio.registrar_cita("12345678", FECHA_FUTURA, "09:30", "General", "12345", "AM")
    servicio.cargar_catalogo_inicial()
    servicio.guardar()
    repo = servicio.repositorio
    repo.limpiar()
    repo.cargar()
    assert (len(repo.pacientes), len(repo.citas), len(repo.inventario.medicamentos)) == (1, 1, 15)
    assert repo.citas[0].profesional.colegiatura == "12345"


def test_archivo_danado_lanza_error(servicio):
    with open(servicio.repositorio.archivo, "w", encoding="utf-8") as f:
        f.write("{ esto no es json")
    with pytest.raises(ErrorValidacion, match="dañado"):
        servicio.repositorio.cargar()


def test_cargar_sin_archivo_no_falla(servicio):
    servicio.repositorio.cargar()  # Primera ejecución: aún no existe el archivo
    assert servicio.repositorio.pacientes == []


# ------------------------- Reportes funcionales ---------------------------
def test_filter_citas_por_estado(datos):
    assert len(reportes.filtrar_por_estado(datos.citas, "Programada")) == 1


def test_reduce_cuenta_atendidas(datos):
    assert reportes.contar_atendidas(datos.citas) == 1


def test_edad_promedio(datos):
    esperado = round(sum(p.edad for p in datos.pacientes) / 2, 1)
    assert reportes.edad_promedio(datos.pacientes) == esperado


def test_map_resumen_de_inventario(datos):
    filas = reportes.resumen_inventario(datos.inventario.medicamentos)
    assert filas == [("M001", "Paracetamol", 50, "OK"), ("M002", "Amoxicilina", 10, "REPONER")]


def test_list_comprehension_por_reponer(datos):
    assert reportes.medicamentos_por_reponer(datos.inventario.medicamentos) == ["Amoxicilina"]


def test_conjunto_de_especialidades(datos):
    assert reportes.especialidades_atendidas(datos.citas) == ["Medicina general", "Obstetricia"]


def test_cola_de_atencion_en_orden(datos):
    cola = reportes.cola_de_atencion(datos.citas, date(2099, 12, 15))
    assert cola.popleft().paciente.nombres == "María"


def test_resumen_es_inmutable(datos):
    resumen = reportes.generar_resumen(datos.pacientes, datos.citas,
                                       datos.inventario.medicamentos)
    assert (resumen.pacientes, resumen.atendidas, resumen.por_reponer) == (2, 1, ("Amoxicilina",))
    with pytest.raises(AttributeError):
        resumen.atendidas = 99


def test_fecha_en_espanol_con_12_horas():
    assert (reportes.formatear_fecha(datetime(2026, 12, 7, 15, 30))
            == "lunes 07 de diciembre de 2026, 03:30 p. m.")


def test_separadores_automaticos_de_fecha_y_hora():
    assert autoformato_fecha("07122026") == "07/12/2026"
    assert autoformato_fecha("0712") == "07/12"
    assert autoformato_fecha("07/12/2026999") == "07/12/2026"
    assert autoformato_hora("0930") == "09:30"
