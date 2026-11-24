"""Fixtures compartidas para las pruebas de aceptación."""

import pytest
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from src.adapters.inbound.api.app import create_app
from src.adapters.inbound.cli import app as cli_app
from src.application.services import IncidentService


@pytest.fixture
def client() -> TestClient:
    """Cliente HTTP en memoria sobre la app FastAPI."""
    return TestClient(create_app())


@pytest.fixture
def runner() -> CliRunner:
    """Ejecutor de comandos Typer."""
    return CliRunner()


@pytest.fixture
def service() -> IncidentService:
    """Caso de uso compartido de triaje."""
    return IncidentService()
