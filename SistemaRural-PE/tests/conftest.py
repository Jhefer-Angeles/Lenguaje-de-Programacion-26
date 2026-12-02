"""Preparación común para las pruebas (fixtures de pytest)."""

import os
import sys

import pytest

# Permite importar el paquete sistemarural desde la carpeta tests
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sistemarural.repositorio import Repositorio  # noqa: E402
from sistemarural.servicio import ServicioSalud  # noqa: E402

FECHA_FUTURA = "15/12/2099"


@pytest.fixture
def servicio(tmp_path):
    """Servicio limpio que guarda en un archivo temporal."""
    repo = Repositorio()
    repo.limpiar()
    repo.archivo = str(tmp_path / "datos_prueba.json")
    return ServicioSalud(repo)


@pytest.fixture
def paciente(servicio):
    return servicio.registrar_paciente(
        "ana", "pérez quispe", "12345678", "01/01/1990", "987654321", True)


@pytest.fixture
def medico(servicio):
    return servicio.registrar_personal("Médico", "Carlos", "Díaz", "12345")


@pytest.fixture
def enfermero(servicio):
    return servicio.registrar_personal("Enfermero", "Rosa", "Mendoza", "23456")
