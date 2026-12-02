"""20 pruebas de la pestaña Personal: herencia, polimorfismo, Factory y validaciones."""

import pytest

from sistemarural.excepciones import ErrorValidacion
from sistemarural.fabrica import FabricaPersonal
from sistemarural.persona import Persona
from sistemarural.personal import Enfermero, Medico, Obstetra, PersonalSalud


def test_crear_medico_con_sus_datos():
    medico = Medico("Carlos", "Díaz Vargas", "12345")
    assert medico.nombre_completo() == "Carlos Díaz Vargas"
    assert medico.colegiatura == "12345"


def test_medico_puede_recetar():
    assert Medico("Carlos", "Díaz", "12345").puede_recetar() is True


def test_obstetra_puede_recetar():
    assert Obstetra("Elena", "Cruz", "34567").puede_recetar() is True


def test_enfermero_no_puede_recetar():
    assert Enfermero("Rosa", "Mendoza", "23456").puede_recetar() is False


def test_descripcion_del_medico():
    assert Medico("Carlos", "Díaz", "12345").descripcion().startswith("Dr(a).")


def test_descripcion_del_enfermero():
    assert Enfermero("Rosa", "Mendoza", "23456").descripcion().startswith("Lic.")


def test_descripcion_del_obstetra():
    assert Obstetra("Elena", "Cruz", "34567").descripcion().startswith("Obst.")


def test_cargo_es_atributo_de_clase():
    medico = Medico("Carlos", "Díaz", "12345")
    assert medico.cargo == Medico.CARGO == "Médico"


def test_colegiatura_con_letras_se_rechaza():
    with pytest.raises(ErrorValidacion):
        Medico("Carlos", "Díaz", "12A45")


def test_colegiatura_muy_corta_se_rechaza():
    with pytest.raises(ErrorValidacion):
        Enfermero("Rosa", "Mendoza", "123")


def test_nombre_solo_letras_y_maximo_50():
    with pytest.raises(ErrorValidacion):
        Obstetra("Elena2", "Cruz", "34567")
    with pytest.raises(ErrorValidacion, match="50"):
        Medico("Carlos", "D" * 51, "12345")
    assert len(Medico("Carlos", "D" * 50, "12345").apellidos) == 50


def test_nombres_se_normalizan():
    medico = Medico("  carlos   alberto ", "díaz", "12345")
    assert medico.nombres == "Carlos Alberto"


def test_personal_salud_es_abstracta():
    with pytest.raises(TypeError):
        PersonalSalud("Ana", "Vega", "45678")


def test_todo_el_personal_hereda_de_persona():
    personal = [Medico("Carlos", "Díaz", "12345"), Enfermero("Rosa", "Mendoza", "23456"),
                Obstetra("Elena", "Cruz", "34567")]
    assert all(isinstance(p, Persona) for p in personal)


def test_no_se_repite_la_colegiatura(servicio, medico):
    with pytest.raises(ErrorValidacion, match="colegiatura"):
        servicio.registrar_personal("Obstetra", "Elena", "Cruz", "12345")


# ---------------------- Patrón Factory (FabricaPersonal) ----------------------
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


def test_cargos_disponibles_en_la_lista():
    assert FabricaPersonal.cargos_disponibles() == ["Enfermero", "Médico", "Obstetra"]
