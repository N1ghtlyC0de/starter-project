"""Pruebas unitarias del adaptador primario MCP (`src/adapters/inbound/mcp_server.py`)."""

from datetime import datetime
import json
import re
from typing import List, Optional

import pytest
from typer.testing import CliRunner

from src.adapters.inbound import cli as cli_module
from src.adapters.inbound import mcp_server
from src.adapters.inbound.cli import app as cli_app
from src.adapters.outbound.factory import create_incident_service
from src.adapters.outbound.sqlite_repository import SQLiteIncidentRepository
from src.application.services import (
    IncidentAlreadyExistsError,
    IncidentNotFoundError,
    InvalidReferenceTimeError,
    ValidationError,
)
from src.domain.models import Incident

REPORT_P0 = (
    "URGENTE: El gateway de pagos devuelve HTTP 502 Bad Gateway en todas "
    "las transacciones con tarjeta de crédito desde hace 12 minutos. "
    "Ningún comercio puede cobrar."
)


class _FailingRepository:
    """Repositorio mínimo cuyo chequeo de salud informa indisponibilidad."""

    def save_incident(
        self, incident: Incident, duplicate_group_key: Optional[str] = None
    ) -> None:
        raise NotImplementedError

    def get_incident(self, incident_id: str) -> Optional[Incident]:
        raise NotImplementedError

    def find_open_duplicates(
        self, duplicate_group_key: str, exclude_incident_id: Optional[str] = None
    ) -> List[Incident]:
        raise NotImplementedError

    def list_active_incidents(
        self, component_filter: Optional[str] = None
    ) -> List[Incident]:
        raise NotImplementedError

    def check_health(self) -> bool:
        return False


@pytest.fixture
def isolated_repo(monkeypatch: pytest.MonkeyPatch) -> SQLiteIncidentRepository:
    """Inyecta un repositorio SQLite en memoria aislado para cada prueba MCP."""
    repo = SQLiteIncidentRepository()
    monkeypatch.setattr(
        mcp_server, "service", create_incident_service(repository=repo)
    )
    return repo


def test_mcp_tools_registered_with_detailed_docstrings() -> None:
    """Las 5 herramientas MCP están registradas y cuentan con docstrings detallados."""
    expected_tools = {
        "triage_incident",
        "create_incident",
        "get_active_incidents_summary",
        "evaluate_incident_sla",
        "check_health",
    }
    registered = {tool.name: tool for tool in mcp_server.mcp._tool_manager.list_tools()}
    assert expected_tools.issubset(registered.keys())

    for name in expected_tools:
        description = registered[name].description or ""
        assert "\n" in description
        assert "Funcionamiento y efectos:" in description
        assert "Args:" in description
        assert "Returns:" in description
        assert "Raises:" in description


def test_mcp_triage_incident_and_validation(
    isolated_repo: SQLiteIncidentRepository,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """triage_incident devuelve la clasificación determinista sin escribir en stdout."""
    result = mcp_server.triage_incident("INC-MCP-1", REPORT_P0)
    assert result["incident_id"] == "INC-MCP-1"
    assert result["severity"] == "P0"
    assert result["component"] == "payments-gateway"
    assert result["recommended_team"] == "Backend-Core"
    assert result["duplicate_group_key"] == "payments-gateway:http-502"
    assert isolated_repo.get_incident("INC-MCP-1") is None
    assert capsys.readouterr().out == ""

    with pytest.raises(ValidationError):
        mcp_server.triage_incident("   ", REPORT_P0)


def test_mcp_create_incident_duplicates_and_errors(
    isolated_repo: SQLiteIncidentRepository,
) -> None:
    """create_incident persiste, serializa ISO 8601 y detecta duplicados abiertos."""
    resolved = Incident(
        incident_id="INC-RES",
        title="Caída resuelta",
        component="payments-gateway",
        severity="P0",
        status="RESOLVED",
        created_at=datetime(2026, 11, 1, 8, 0, 0),
        resolved_at=datetime(2026, 11, 1, 8, 30, 0),
        duplicate_group_key="payments-gateway:http-502",
    )
    isolated_repo.save_incident(resolved, duplicate_group_key=resolved.duplicate_group_key)

    first = mcp_server.create_incident(
        title="Caída pagos",
        raw_text=REPORT_P0,
        incident_id="INC-FIRST",
        created_at="2026-11-09T08:00:00",
    )
    assert first["incident_id"] == "INC-FIRST"
    assert first["status"] == "OPEN"
    assert first["created_at"] == "2026-11-09T08:00:00"
    assert first["is_duplicate"] is False
    assert first["duplicate_of"] is None

    second = mcp_server.create_incident(
        title="Segunda caída pagos",
        raw_text=REPORT_P0,
        created_at="2026-11-09T08:15:00",
    )
    assert re.fullmatch(r"INC-[0-9A-F]{8}", second["incident_id"])
    assert second["is_duplicate"] is True
    assert second["duplicate_of"] == "INC-FIRST"

    with pytest.raises(IncidentAlreadyExistsError):
        mcp_server.create_incident(
            title="Colisión", raw_text=REPORT_P0, incident_id="INC-FIRST"
        )

    with pytest.raises(ValueError):
        mcp_server.create_incident(
            title="Fecha mala", raw_text=REPORT_P0, created_at="fecha-invalida"
        )


def test_mcp_summary_and_cli_parity(
    isolated_repo: SQLiteIncidentRepository,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """get_active_incidents_summary coincide con la salida JSON de la CLI."""
    isolated_repo.save_incident(
        Incident(
            incident_id="INC-ACT-1",
            title="Caída de pagos",
            component="payments-gateway",
            severity="P0",
            status="OPEN",
            created_at=datetime(2026, 11, 9, 9, 0, 0),
        )
    )
    isolated_repo.save_incident(
        Incident(
            incident_id="INC-RES-1",
            title="Resuelto",
            component="payments-gateway",
            severity="P0",
            status="RESOLVED",
            created_at=datetime(2026, 11, 9, 8, 0, 0),
            resolved_at=datetime(2026, 11, 9, 8, 30, 0),
        )
    )
    monkeypatch.setattr(
        cli_module, "service", create_incident_service(repository=isolated_repo)
    )
    runner = CliRunner()

    ref_time = "2026-11-09T12:00:00"
    mcp_summary = mcp_server.get_active_incidents_summary(reference_time=ref_time)
    cli_result = runner.invoke(cli_app, ["summary", "--reference-time", ref_time])
    assert cli_result.exit_code == 0
    # El MCP añade (V3) `untrusted_content_warning`, propio de su frontera; la CLI
    # no. La paridad se evalúa sobre el resto de campos.
    assert "untrusted_content_warning" in mcp_summary
    mcp_summary_core = {
        k: v for k, v in mcp_summary.items() if k != "untrusted_content_warning"
    }
    assert mcp_summary_core == json.loads(cli_result.stdout)
    assert mcp_summary["total_active"] == 1
    assert mcp_summary["breached_count"] == 1

    empty = mcp_server.get_active_incidents_summary(
        component="frontend-ui", reference_time=ref_time
    )
    assert "untrusted_content_warning" in empty
    empty_core = {
        k: v for k, v in empty.items() if k != "untrusted_content_warning"
    }
    assert empty_core == {"total_active": 0, "breached_count": 0, "incidents": []}


def test_mcp_evaluate_incident_sla_and_errors(
    isolated_repo: SQLiteIncidentRepository,
) -> None:
    """evaluate_incident_sla respeta horario hábil P2 y lanza errores tipados."""
    isolated_repo.save_incident(
        Incident(
            incident_id="INC-P2",
            title="Reportes lentos",
            component="reporting-api",
            severity="P2",
            status="OPEN",
            created_at=datetime(2026, 11, 6, 17, 0, 0),
        )
    )

    sla = mcp_server.evaluate_incident_sla("INC-P2", reference_time="2026-11-09T09:00:00")
    assert sla == {
        "incident_id": "INC-P2",
        "severity": "P2",
        "elapsed_minutes": 120,
        "allowed_minutes": 480,
        "remaining_minutes": 360,
        "is_breached": False,
        "requires_escalation": False,
    }

    with pytest.raises(IncidentNotFoundError):
        mcp_server.evaluate_incident_sla("INC-NOPE")

    with pytest.raises(InvalidReferenceTimeError):
        mcp_server.evaluate_incident_sla("INC-P2", reference_time="2026-11-06T16:00:00")


def test_mcp_check_health_ok_and_unavailable(
    isolated_repo: SQLiteIncidentRepository,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """check_health devuelve ok/connected y error/unavailable sin escribir en stdout."""
    assert mcp_server.check_health() == {"status": "ok", "database": "connected"}

    monkeypatch.setattr(
        mcp_server, "service", create_incident_service(repository=_FailingRepository())
    )
    assert mcp_server.check_health() == {"status": "error", "database": "unavailable"}
    assert capsys.readouterr().out == ""
