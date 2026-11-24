"""Pruebas de aceptación de la especificación 001 — Triaje multi-interfaz."""

import json

from fastapi.testclient import TestClient
from typer.testing import CliRunner

from src.adapters.inbound.cli import app as cli_app

PAYMENTS_502 = (
    "URGENTE: El gateway de pagos devuelve HTTP 502 Bad Gateway en todas las "
    "transacciones con tarjeta de crédito desde hace 12 minutos. "
    "Ningún comercio puede cobrar."
)
LOCKED_ACCOUNT_TODAY = (
    "He intentado ingresar a mi cuenta tres veces y ahora aparece bloqueada. "
    "Necesito acceder hoy mismo porque debo enviar el informe de cierre a la junta directiva."
)


def test_http_payments_502_returns_p0(client: TestClient) -> None:
    """Escenario 1: caída crítica de pagos por HTTP 502."""
    response = client.post(
        "/api/v1/incidents/triage",
        json={"incident_id": "INC-1001", "raw_text": PAYMENTS_502},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["severity"] == "P0"
    assert data["component"] == "payments-gateway"
    assert data["recommended_team"] == "Backend-Core"
    assert data["duplicate_group_key"] == "payments-gateway:http-502"


def test_http_locked_account_does_not_false_positive_p0(client: TestClient) -> None:
    """Escenario 2: cuenta individual bloqueada mencionando 'hoy'."""
    response = client.post(
        "/api/v1/incidents/triage",
        json={"incident_id": "INC-1002", "raw_text": LOCKED_ACCOUNT_TODAY},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["severity"] == "P2"
    assert data["recommended_team"] == "Security-IAM"


def test_http_blank_inputs_return_422(client: TestClient) -> None:
    """Escenario 3: entradas vacías o con solo espacios."""
    for payload in (
        {"incident_id": "INC-1002", "raw_text": "   "},
        {"incident_id": "", "raw_text": LOCKED_ACCOUNT_TODAY},
    ):
        response = client.post("/api/v1/incidents/triage", json=payload)
        assert response.status_code == 422


def test_cli_parity_and_blank_input(runner: CliRunner) -> None:
    """Escenario 4: paridad CLI/HTTP y códigos de salida."""
    ok = runner.invoke(
        cli_app,
        ["triage", "--incident-id", "INC-1001", "--raw-text", PAYMENTS_502],
    )
    assert ok.exit_code == 0
    data = json.loads(ok.stdout)
    assert data["severity"] == "P0"
    assert data["recommended_team"] == "Backend-Core"

    bad = runner.invoke(
        cli_app,
        ["triage", "--incident-id", "", "--raw-text", PAYMENTS_502],
    )
    assert bad.exit_code == 1
