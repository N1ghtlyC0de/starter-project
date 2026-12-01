"""Pruebas de aceptación de la especificación 003 — Ciclo de vida, duplicados y SLA."""

from datetime import datetime, timezone
import json
import re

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

REPORT = (
    "URGENTE: El gateway de pagos devuelve HTTP 502 Bad Gateway en todas "
    "las transacciones con tarjeta de crédito desde hace 12 minutos. "
    "Ningún comercio puede cobrar."
)
DUPLICATE_KEY = "payments-gateway:http-502"
FRIDAY = datetime(2026, 11, 6, 17, 0, 0)
MONDAY = datetime(2026, 11, 9, 9, 0, 0)


def _seed(repository: IncidentRepositoryPort) -> None:
    """Prepara el estado inicial de cada prueba con almacenamiento aislado."""
    rows = (
        Incident(
            incident_id="INC-OLD",
            title="Caída anterior",
            component="payments-gateway",
            severity="P0",
            status="OPEN",
            created_at=datetime(2026, 11, 9, 8, 0, 0),
            duplicate_group_key=DUPLICATE_KEY,
        ),
        Incident(
            incident_id="INC-NEW",
            title="Caída reciente",
            component="payments-gateway",
            severity="P0",
            status="IN_PROGRESS",
            created_at=datetime(2026, 11, 9, 8, 30, 0),
            duplicate_group_key=DUPLICATE_KEY,
        ),
        Incident(
            incident_id="INC-RESOLVED",
            title="Caída ya resuelta",
            component="payments-gateway",
            severity="P0",
            status="RESOLVED",
            created_at=datetime(2026, 11, 1, 8, 0, 0),
            resolved_at=datetime(2026, 11, 1, 8, 30, 0),
            duplicate_group_key=DUPLICATE_KEY,
        ),
        Incident(
            incident_id="INC-P2",
            title="Reportes lentos",
            component="reporting-api",
            severity="P2",
            status="OPEN",
            created_at=FRIDAY,
        ),
        Incident(
            incident_id="INC-AWARE",
            title="Reportes lentos (UTC)",
            component="reporting-api",
            severity="P2",
            status="OPEN",
            created_at=FRIDAY.replace(tzinfo=timezone.utc),
        ),
    )
    for row in rows:
        repository.save_incident(row, duplicate_group_key=row.duplicate_group_key)


@pytest.fixture
def repository() -> IncidentRepositoryPort:
    """Repositorio SQLite en memoria sembrado para esta prueba."""
    instance: IncidentRepositoryPort = SQLiteIncidentRepository()
    _seed(instance)
    return instance


@pytest.fixture
def api_client(repository: IncidentRepositoryPort) -> TestClient:
    """Cliente HTTP sobre el repositorio sembrado en esta prueba."""
    return TestClient(create_app(repository=repository))


@pytest.fixture
def cli_runner(monkeypatch: pytest.MonkeyPatch) -> CliRunner:
    """CLI con su propio repositorio sembrado de forma idéntica."""
    cli_repository: IncidentRepositoryPort = SQLiteIncidentRepository()
    _seed(cli_repository)
    monkeypatch.setattr(
        cli_module, "service", IncidentService(repository=cli_repository)
    )
    return CliRunner()


def test_bdd_escenario_1_registro_sin_duplicados() -> None:
    """Escenario 1: registro nuevo devuelve 201 con clasificación y sin duplicado."""
    client = TestClient(create_app(repository=SQLiteIncidentRepository()))
    response = client.post(
        "/api/v1/incidents",
        json={
            "title": "Caída de pagos",
            "raw_text": REPORT,
            "incident_id": "INC-NUEVO",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["incident_id"] == "INC-NUEVO"
    assert data["title"] == "Caída de pagos"
    assert data["severity"] == "P0"
    assert data["component"] == "payments-gateway"
    assert data["recommended_team"] == "Backend-Core"
    assert data["duplicate_group_key"] == DUPLICATE_KEY
    assert data["status"] == "OPEN"
    assert data["is_duplicate"] is False
    assert data["duplicate_of"] is None

    generated = client.post(
        "/api/v1/incidents",
        json={"title": "Otra caída", "raw_text": REPORT},
    )
    assert generated.status_code == 201
    assert re.fullmatch(r"INC-[0-9A-F]{8}", generated.json()["incident_id"])


def test_bdd_escenario_2_duplicado_abierto_ignora_resuelto(
    api_client: TestClient,
) -> None:
    """Escenario 2: duplicado abierto más antiguo, sin confundir RESOLVED."""
    payload = {
        "title": "Otro reporte de pagos",
        "raw_text": REPORT,
        "incident_id": "INC-DUP",
    }
    response = api_client.post("/api/v1/incidents", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["is_duplicate"] is True
    assert data["duplicate_of"] == "INC-OLD"
    assert data["status"] == "OPEN"
    assert data["severity"] == "P0"

    assert api_client.post("/api/v1/incidents", json=payload).status_code == 409
    invalid = api_client.post(
        "/api/v1/incidents",
        json={"title": "   ", "raw_text": REPORT, "incident_id": "INC-VACIO"},
    )
    assert invalid.status_code == 422


def test_bdd_escenario_3_auditoria_sla_determinista(
    api_client: TestClient,
) -> None:
    """Escenario 3: P2 viernes 17:00 -> lunes 09:00 = 120/480/360 sin banderas."""
    for incident_id in ("INC-P2", "INC-AWARE"):
        response = api_client.get(
            f"/api/v1/incidents/{incident_id}/sla",
            params={"reference_time": MONDAY.isoformat()},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["incident_id"] == incident_id
        assert data["elapsed_minutes"] == 120
        assert data["allowed_minutes"] == 480
        assert data["remaining_minutes"] == 360
        assert data["is_breached"] is False
        assert data["requires_escalation"] is False


def test_bdd_escenario_4_sla_inexistente_y_referencia_invalida(
    api_client: TestClient,
) -> None:
    """Escenario 4: 404 para ID inexistente y 422 para referencia anterior."""
    missing = api_client.get("/api/v1/incidents/INC-NOPE/sla")
    assert missing.status_code == 404

    invalid = api_client.get(
        "/api/v1/incidents/INC-P2/sla",
        params={"reference_time": "2026-11-06T16:00:00"},
    )
    assert invalid.status_code == 422


def test_bdd_escenario_5_paridad_cli_api(
    api_client: TestClient, cli_runner: CliRunner
) -> None:
    """Escenario 5: `create` y `sla` por CLI devuelven el mismo JSON que la API."""
    created_http = api_client.post(
        "/api/v1/incidents",
        json={
            "title": "Caída de pagos",
            "raw_text": REPORT,
            "incident_id": "INC-PARITY",
            "created_at": "2026-11-09T08:00:00",
        },
    )
    assert created_http.status_code == 201
    created_cli = cli_runner.invoke(
        cli_app,
        [
            "create",
            "--title",
            "Caída de pagos",
            "--raw-text",
            REPORT,
            "--incident-id",
            "INC-PARITY",
            "--created-at",
            "2026-11-09T08:00:00",
        ],
    )
    assert created_cli.exit_code == 0
    assert json.loads(created_cli.stdout) == created_http.json()

    sla_http = api_client.get(
        "/api/v1/incidents/INC-PARITY/sla",
        params={"reference_time": "2026-11-09T09:00:00"},
    )
    assert sla_http.status_code == 200
    sla_cli = cli_runner.invoke(
        cli_app,
        [
            "sla",
            "--incident-id",
            "INC-PARITY",
            "--reference-time",
            "2026-11-09T09:00:00",
        ],
    )
    assert sla_cli.exit_code == 0
    assert json.loads(sla_cli.stdout) == sla_http.json()

    blank = cli_runner.invoke(
        cli_app, ["create", "--title", "   ", "--raw-text", REPORT]
    )
    assert blank.exit_code == 1
