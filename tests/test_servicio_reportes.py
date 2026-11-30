"""Pruebas de las reglas de negocio y de los reportes funcionales."""

from datetime import date

import pytest

from sistemarural import reportes
from sistemarural.excepciones import ErrorValidacion


def test_paciente_duplicado(servicio, paciente):
    with pytest.raises(ErrorValidacion, match="ya está registrado"):
        servicio.registrar_paciente("Otra", "Persona", "12345678", "02/02/1992", "", True)


def test_cita_valida_y_cita_en_el_pasado(servicio, paciente):
    cita = servicio.registrar_cita("12345678", "01/01/2099", "09:30", "Medicina general")
    assert cita.estado == "Programada"
    with pytest.raises(ErrorValidacion, match="pasado"):
        servicio.registrar_cita("12345678", "01/01/2000", "09:30", "Medicina general")


def test_choque_de_horario(servicio, paciente):
    servicio.registrar_cita("12345678", "01/01/2099", "09:30", "Medicina general")
    with pytest.raises(ErrorValidacion, match="a esa hora"):
        servicio.registrar_cita("12345678", "01/01/2099", "09:30", "Obstetricia")


def test_flujo_de_estados_de_la_cita(servicio, paciente):
    cita = servicio.registrar_cita("12345678", "01/01/2099", "10:00", "Medicina general")
    servicio.atender_cita(cita)
    assert cita.estado == "Atendida"
    with pytest.raises(ErrorValidacion):
        servicio.cancelar_cita(cita)  # Una cita atendida ya no se cancela


def test_no_elimina_paciente_con_citas_programadas(servicio, paciente):
    cita = servicio.registrar_cita("12345678", "01/01/2099", "10:00", "Medicina general")
    with pytest.raises(ErrorValidacion):
        servicio.eliminar_paciente(paciente)
    servicio.cancelar_cita(cita)
    servicio.eliminar_paciente(paciente)
    assert servicio.repositorio.pacientes == []


def test_reportes_funcionales(servicio, paciente):
    servicio.registrar_paciente("María", "Quispe", "87654321", "15/06/2000", "", True)
    c1 = servicio.registrar_cita("12345678", "01/01/2099", "08:00", "medicina general")
    servicio.registrar_cita("87654321", "01/01/2099", "08:30", "obstetricia")
    servicio.atender_cita(c1)
    servicio.registrar_medicamento("M001", "Paracetamol", 50, 20)
    servicio.registrar_medicamento("M002", "Amoxicilina", 10, 20)

    repo = servicio.repositorio
    resumen = reportes.generar_resumen(repo.pacientes, repo.citas,
                                       repo.inventario.medicamentos)
    assert (resumen.pacientes, resumen.atendidas, resumen.programadas) == (2, 1, 1)
    assert resumen.por_reponer == ("Amoxicilina",)
    assert resumen.especialidades == ("Medicina general", "Obstetricia")
    with pytest.raises(AttributeError):
        resumen.atendidas = 99  # El resumen es inmutable

    cola = reportes.cola_de_atencion(repo.citas, date(2099, 1, 1))
    assert cola.popleft().paciente.nombres == "María"


def test_busqueda_con_filter(servicio, paciente):
    servicio.registrar_paciente("María", "Quispe", "87654321", "15/06/2000", "", True)
    encontrados = reportes.buscar_pacientes(servicio.repositorio.pacientes, "maría")
    assert [p.nombres for p in encontrados] == ["María"]


def test_fecha_en_espanol():
    from datetime import datetime
    texto = reportes.formatear_fecha(datetime(2026, 12, 7, 9, 30))
    assert texto == "lunes 07 de diciembre de 2026, 09:30"
