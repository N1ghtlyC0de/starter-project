"""Pruebas de aceptación de la especificación 002 — Resumen de incidentes activos."""

from datetime import datetime
import json

from fastapi.testclient import TestClient
import pytest
from typer.testing import CliRunner

from src.adapters.inbound import cli as cli_module
from src.adapters.inbound.api.app import create_app
from src.adapters.inbound.cli import app as cli_app
from src.adapters.outbound.sqlite_repository import SQLiteIncidentRepository
from src.application.ports import IncidentRepositoryPort
from src.application.services import IncidentService
from src.domain.models import Incident

REFERENCE_TIME = datetime(2026, 11, 9, 12, 0, 0)
DETAIL_FIELDS = {
    "title",
    "component",
    "severity",
    "status",
    "elapsed_minutes",
    "requires_escalation",
}


@pytest.fixture
def seeded_repository() -> IncidentRepositoryPort:
    """Cada prueba siembra su propio estado en SQLite en memoria."""
    repository = SQLiteIncidentRepository()
    rows = (
        Incident(
            incident_id="INC-A",
            title="Caída de pagos",
            component="payments-gateway",
            severity="P0",
            status="OPEN",
            created_at=datetime(2026, 11, 9, 9, 0, 0),
        ),
        Incident(
            incident_id="INC-B",
            title="Degradación de autenticación",
            component="auth-identity",
            severity="P1",
            status="IN_PROGRESS",
            created_at=datetime(2026, 11, 9, 9, 0, 0),
        ),
        Incident(
            incident_id="INC-C",
            title="Reportes lentos",
            component="payments-gateway",
            severity="P2",
            status="OPEN",
            created_at=datetime(2026, 11, 9, 8, 0, 0),
        ),
        Incident(
            incident_id="INC-D",
            title="Pagos ya resueltos",
            component="payments-gateway",
            severity="P0",
            status="RESOLVED",
            created_at=datetime(2026, 11, 9, 8, 0, 0),
            resolved_at=datetime(2026, 11, 9, 8, 30, 0),
        ),
    )
    for incident in rows:
        repository.save_incident(incident)
    return repository


@pytest.fixture
def api_client(seeded_repository: IncidentRepositoryPort) -> TestClient:
    """Cliente HTTP sobre el repositorio sembrado en esta prueba."""
    return TestClient(create_app(repository=seeded_repository))


@pytest.fixture
def cli_runner(
    seeded_repository: IncidentRepositoryPort, monkeypatch: pytest.MonkeyPatch
) -> CliRunner:
    """Ejecutor CLI con el mismo caso de uso y repositorio sembrado."""
    monkeypatch.setattr(
        cli_module, "service", IncidentService(repository=seeded_repository)
    )
    return CliRunner()


def test_bdd_escenario_1_resumen_global_sin_resolved(
    api_client: TestClient,
) -> None:
    """Escenario 1: resumen global de activos sin incluir RESOLVED."""
    response = api_client.get(
        "/api/v1/incidents/summary",
        params={"reference_time": REFERENCE_TIME.isoformat()},
    )
    assert response.status_code == 200
    data = response.json()
    assert set(data) == {"total_active", "breached_count", "incidents"}
    assert data["total_active"] == 3
    assert data["breached_count"] == 1
    assert len(data["incidents"]) == 3
    assert all(item["status"] != "RESOLVED" for item in data["incidents"])
    assert all(set(item) == DETAIL_FIELDS for item in data["incidents"])
    p0 = next(item for item in data["incidents"] if item["severity"] == "P0")
    p1 = next(item for item in data["incidents"] if item["severity"] == "P1")
    # 180 min con SLA P0 de 60: incumplido y en escalamiento.
    assert p0["elapsed_minutes"] == 180
    assert p0["requires_escalation"] is True
    # 180 min con SLA P1 de 240: exactamente el 75 %, escala sin incumplir.
    assert p1["elapsed_minutes"] == 180
    assert p1["requires_escalation"] is True


def test_bdd_escenario_2_filtro_por_componente(api_client: TestClient) -> None:
    """Escenario 2: el filtro por componente reduce total y detalle."""
    response = api_client.get(
        "/api/v1/incidents/summary",
        params={
            "component": "payments-gateway",
            "reference_time": REFERENCE_TIME.isoformat(),
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_active"] == 2
    assert data["breached_count"] == 1
    assert [item["component"] for item in data["incidents"]] == [
        "payments-gateway",
        "payments-gateway",
    ]


def test_bdd_escenario_3_caso_vacio(
    api_client: TestClient, cli_runner: CliRunner
) -> None:
    """Escenario 3: componente sin activos devuelve resumen vacío y éxito."""
    response = api_client.get(
        "/api/v1/incidents/summary",
        params={
            "component": "frontend-ui",
            "reference_time": REFERENCE_TIME.isoformat(),
        },
    )
    assert response.status_code == 200
    assert response.json() == {
        "total_active": 0,
        "breached_count": 0,
        "incidents": [],
    }

    result = cli_runner.invoke(
        cli_app,
        [
            "summary",
            "--component",
            "frontend-ui",
            "--reference-time",
            REFERENCE_TIME.isoformat(),
        ],
    )
    assert result.exit_code == 0
    assert json.loads(result.stdout) == response.json()


def test_bdd_escenario_4_paridad_cli_api(
    api_client: TestClient, cli_runner: CliRunner
) -> None:
    """Escenario 4: API y CLI devuelven el mismo resumen para el mismo estado."""
    response = api_client.get(
        "/api/v1/incidents/summary",
        params={"reference_time": REFERENCE_TIME.isoformat()},
    )
    result = cli_runner.invoke(
        cli_app, ["summary", "--reference-time", REFERENCE_TIME.isoformat()]
    )
    assert result.exit_code == 0
    assert json.loads(result.stdout) == response.json()


def test_sqlite_repository_cumple_incident_repository_port() -> None:
    """El adaptador SQLite satisface estructuralmente el puerto de aplicación."""
    repository = SQLiteIncidentRepository()
    assert isinstance(repository, IncidentRepositoryPort)
    port: IncidentRepositoryPort = repository
    assert port.check_health() is True
