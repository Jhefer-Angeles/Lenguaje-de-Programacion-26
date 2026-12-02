"""20 pruebas de la pestaña Citas: hora de 12 horas (AM/PM), estados y choques."""

import pytest

from conftest import FECHA_FUTURA
from sistemarural.excepciones import ErrorValidacion
from sistemarural.formato import autoformato_fecha, autoformato_hora


def cita(servicio, hora="09:30", periodo="AM", dni="12345678", coleg=None,
         fecha=FECHA_FUTURA, especialidad="Medicina general"):
    return servicio.registrar_cita(dni, fecha, hora, especialidad, coleg, periodo)


def test_cita_valida_queda_programada(servicio, paciente):
    assert cita(servicio).estado == "Programada"


def test_hora_am(servicio, paciente):
    assert cita(servicio, "09:30", "AM").fecha_hora.hour == 9


def test_hora_pm_y_mediodia(servicio, paciente):
    assert cita(servicio, "09:30", "PM").fecha_hora.hour == 21
    assert cita(servicio, "12:00", "PM").fecha_hora.hour == 12


def test_citas_se_ordenan_por_fecha_y_hora(servicio, paciente):
    cita(servicio, "04:00", "PM", fecha="20/12/2099")
    cita(servicio, "10:00", "AM", fecha="20/12/2099")
    cita(servicio, "08:00", "AM", fecha="16/12/2099")
    horas = [c.fecha_hora.strftime("%d %H:%M") for c in servicio.repositorio.citas]
    assert horas == ["16 08:00", "20 10:00", "20 16:00"]


def test_separadores_automaticos_de_fecha_y_hora():
    assert autoformato_fecha("15122099") == "15/12/2099"
    assert autoformato_hora("0415") == "04:15"


def test_cita_se_guarda_y_se_recupera(servicio, paciente, medico):
    cita(servicio, "04:15", "PM", coleg="12345")
    servicio.guardar()
    servicio.repositorio.limpiar()
    servicio.repositorio.cargar()
    recuperada = servicio.repositorio.citas[0]
    assert recuperada.fecha_hora.hour == 16 and recuperada.profesional.colegiatura == "12345"


def test_hora_sin_am_ni_pm_se_rechaza(servicio, paciente):
    with pytest.raises(ErrorValidacion, match="AM o PM"):
        cita(servicio, "09:30", None)


def test_hora_13_no_existe_en_12_horas(servicio, paciente):
    with pytest.raises(ErrorValidacion):
        cita(servicio, "13:00", "PM")


def test_fecha_invalida(servicio, paciente):
    with pytest.raises(ErrorValidacion):
        cita(servicio, fecha="31/02/2099")


def test_cita_en_el_pasado(servicio, paciente):
    with pytest.raises(ErrorValidacion, match="pasado"):
        cita(servicio, fecha="01/01/2000")


def test_especialidad_obligatoria(servicio, paciente):
    with pytest.raises(ErrorValidacion, match="especialidad"):
        cita(servicio, especialidad="  ")


def test_paciente_no_registrado(servicio):
    with pytest.raises(ErrorValidacion, match="No se encontró"):
        cita(servicio, dni="99999999")


def test_choque_del_mismo_paciente(servicio, paciente):
    cita(servicio)
    with pytest.raises(ErrorValidacion, match="paciente ya tiene"):
        cita(servicio, especialidad="Obstetricia")


def test_choque_del_mismo_profesional(servicio, paciente, medico):
    servicio.registrar_paciente("María", "Quispe", "87654321", "15/06/2000", "", True)
    cita(servicio, coleg="12345")
    with pytest.raises(ErrorValidacion, match="profesional ya tiene"):
        cita(servicio, dni="87654321", coleg="12345")


def test_distintos_pacientes_a_la_misma_hora_sin_profesional(servicio, paciente):
    servicio.registrar_paciente("María", "Quispe", "87654321", "15/06/2000", "", True)
    cita(servicio)
    assert cita(servicio, dni="87654321").estado == "Programada"


def test_cancelar_libera_el_horario(servicio, paciente):
    servicio.cancelar_cita(cita(servicio))
    assert cita(servicio).estado == "Programada"


def test_atender_cambia_el_estado(servicio, paciente):
    c = cita(servicio)
    servicio.atender_cita(c)
    assert c.estado == "Atendida"


def test_no_se_cancela_una_cita_atendida(servicio, paciente):
    c = cita(servicio)
    servicio.atender_cita(c)
    with pytest.raises(ErrorValidacion):
        servicio.cancelar_cita(c)


def test_no_se_atiende_una_cita_cancelada(servicio, paciente):
    c = cita(servicio)
    servicio.cancelar_cita(c)
    with pytest.raises(ErrorValidacion):
        servicio.atender_cita(c)


def test_no_se_elimina_paciente_con_cita_programada(servicio, paciente):
    cita(servicio)
    with pytest.raises(ErrorValidacion, match="citas programadas"):
        servicio.eliminar_paciente(paciente)
