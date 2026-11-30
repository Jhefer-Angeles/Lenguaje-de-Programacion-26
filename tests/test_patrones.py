"""Pruebas de los patrones Singleton y Factory y de la persistencia."""

import pytest

from sistemarural.excepciones import ErrorValidacion
from sistemarural.fabrica import FabricaPersonal
from sistemarural.personal import Enfermero, Medico, PersonalSalud
from sistemarural.repositorio import Repositorio


def test_singleton_una_sola_instancia():
    assert Repositorio() is Repositorio()


def test_factory_crea_el_tipo_correcto():
    medico = FabricaPersonal.crear("Médico", "Carlos", "Díaz", "12345")
    enfermero = FabricaPersonal.crear("Enfermero", "Rosa", "Mendoza", "23456")
    assert isinstance(medico, Medico) and isinstance(enfermero, Enfermero)
    with pytest.raises(ErrorValidacion):
        FabricaPersonal.crear("Astronauta", "Juan", "Soto", "99999")


def test_factory_extensible_sin_modificar_codigo():
    class Tecnico(PersonalSalud):
        CARGO = "Técnico"

        def descripcion(self):
            return "Técnico de farmacia"

    FabricaPersonal.registrar_cargo("Técnico", Tecnico)
    assert isinstance(FabricaPersonal.crear("Técnico", "Ana", "Vega", "45678"), Tecnico)


def test_dni_no_se_guarda_en_texto_plano(servicio, paciente):
    servicio.guardar()
    with open(servicio.repositorio.archivo, encoding="utf-8") as f:
        contenido = f.read()
    assert "12345678" not in contenido
    assert paciente.dni_hash in contenido


def test_guardar_y_cargar_datos(servicio, paciente):
    servicio.registrar_personal("Médico", "Carlos", "Díaz", "12345")
    servicio.registrar_cita("12345678", "15/12/2099", "09:30", "medicina general", "12345")
    servicio.registrar_medicamento("M001", "Paracetamol", 50, 20)
    servicio.guardar()

    repo = servicio.repositorio
    repo.limpiar()
    repo.cargar()
    assert len(repo.pacientes) == 1 and len(repo.citas) == 1
    assert repo.citas[0].profesional.colegiatura == "12345"
    assert repo.pacientes[0].coincide_dni("12345678")


def test_archivo_danado_lanza_error(servicio):
    with open(servicio.repositorio.archivo, "w", encoding="utf-8") as f:
        f.write("{ esto no es json")
    with pytest.raises(ErrorValidacion, match="dañado"):
        servicio.repositorio.cargar()
