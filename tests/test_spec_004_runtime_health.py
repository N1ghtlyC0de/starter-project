"""Pruebas de aceptación de la especificación 004 — PostgreSQL, salud y contenedores."""

from datetime import datetime
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from fastapi.testclient import TestClient
import psycopg
from psycopg.rows import dict_row
import pytest
from typer.testing import CliRunner

from src.adapters.inbound import cli as cli_module
from src.adapters.inbound.api.app import create_app
from src.adapters.inbound.cli import app as cli_app
from src.adapters.outbound.factory import create_repository
from src.adapters.outbound.postgres_repository import PostgresIncidentRepository
from src.adapters.outbound.sqlite_repository import SQLiteIncidentRepository
from src.application.ports import IncidentRepositoryPort
from src.application.services import IncidentService
from src.domain.models import Incident

REPO_ROOT = Path(__file__).resolve().parent.parent


class _UnavailableRepository:
    """Doble de repositorio cuyo chequeo de salud informa indisponibilidad."""

    def __init__(self, raise_error: bool = False) -> None:
        self._raise_error = raise_error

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
        if self._raise_error:
            raise RuntimeError("Conexión rechazada")
        return False


class _FakePostgresCursor:
    """Cursor en memoria que valida SQL parametrizado %s y emula filas dict."""

    def __init__(
        self,
        store: Dict[str, Dict[str, Any]],
        executed_sql: List[Tuple[str, Any]],
    ) -> None:
        self._store = store
        self._executed_sql = executed_sql
        self._rows: List[Dict[str, Any]] = []

    def __enter__(self) -> "_FakePostgresCursor":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        return None

    def execute(self, query: str, params: Any = None) -> None:
        normalized = " ".join(query.split())
        self._executed_sql.append((normalized, params))
        upper = normalized.upper()

        if upper == "SELECT 1":
            self._rows = [{"?column?": 1}]
        elif upper.startswith("INSERT INTO INCIDENTS"):
            (
                incident_id,
                title,
                component,
                severity,
                status,
                created_at,
                resolved_at,
                duplicate_group_key,
                recommended_team,
            ) = params
            self._store[incident_id] = {
                "incident_id": incident_id,
                "title": title,
                "component": component,
                "severity": severity,
                "status": status,
                "created_at": created_at,
                "resolved_at": resolved_at,
                "duplicate_group_key": duplicate_group_key,
                "recommended_team": recommended_team,
            }
            self._rows = []
        elif upper.startswith("SELECT * FROM INCIDENTS WHERE INCIDENT_ID = %S"):
            row = self._store.get(params[0])
            self._rows = [row] if row is not None else []
        elif upper.startswith("SELECT * FROM INCIDENTS WHERE DUPLICATE_GROUP_KEY = %S"):
            dup_key, s1, s2, s3, exclude_id = params
            allowed = {s1, s2, s3}
            self._rows = sorted(
                (
                    row
                    for row in self._store.values()
                    if row["duplicate_group_key"] == dup_key
                    and row["status"] in allowed
                    and row["incident_id"] != exclude_id
                ),
                key=lambda item: (item["created_at"], item["incident_id"]),
            )
        elif upper.startswith("SELECT * FROM INCIDENTS WHERE STATUS IN (%S, %S)"):
            if "AND COMPONENT = %S" in upper:
                s1, s2, comp = params
                allowed = {s1, s2}
                matches = [
                    row
                    for row in self._store.values()
                    if row["status"] in allowed and row["component"] == comp
                ]
            else:
                s1, s2 = params
                allowed = {s1, s2}
                matches = [
                    row for row in self._store.values() if row["status"] in allowed
                ]
            self._rows = sorted(
                matches, key=lambda item: (item["created_at"], item["incident_id"])
            )
        else:
            self._rows = []

    def fetchone(self) -> Optional[Dict[str, Any]]:
        return self._rows[0] if self._rows else None

    def fetchall(self) -> List[Dict[str, Any]]:
        return list(self._rows)


class _FakePostgresConnection:
    """Conexión en memoria compatible con el contexto `with psycopg.connect(...)`."""

    def __init__(
        self,
        store: Dict[str, Dict[str, Any]],
        executed_sql: List[Tuple[str, Any]],
    ) -> None:
        self._store = store
        self._executed_sql = executed_sql

    def __enter__(self) -> "_FakePostgresConnection":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        return None

    def cursor(self) -> _FakePostgresCursor:
        return _FakePostgresCursor(self._store, self._executed_sql)


def test_bdd_escenario_1_health_ok_http_y_cli(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Escenario 1: GET /health (200) y CLI health (0) devuelven ok/connected."""
    repository = SQLiteIncidentRepository()
    client = TestClient(create_app(repository=repository))
    monkeypatch.setattr(cli_module, "service", IncidentService(repository=repository))
    runner = CliRunner()

    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}

    cli_result = runner.invoke(cli_app, ["health"])
    assert cli_result.exit_code == 0
    assert json.loads(cli_result.stdout) == response.json()


def test_bdd_escenario_2_health_unavailable_http_y_cli(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Escenario 2: GET /health (503) y CLI health (1) devuelven error/unavailable."""
    for repo in (
        _UnavailableRepository(raise_error=False),
        _UnavailableRepository(raise_error=True),
    ):
        client = TestClient(create_app(repository=repo))
        monkeypatch.setattr(cli_module, "service", IncidentService(repository=repo))
        runner = CliRunner()

        response = client.get("/health")
        assert response.status_code == 503
        assert response.json() == {"status": "error", "database": "unavailable"}

        cli_result = runner.invoke(cli_app, ["health"])
        assert cli_result.exit_code == 1
        assert json.loads(cli_result.stdout) == response.json()


def test_bdd_escenario_3_seleccion_dual_sqlite_postgresql_y_puerto(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Escenario 3: selección SQLite/PostgreSQL por DATABASE_URL y paridad del puerto."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert isinstance(create_repository(), SQLiteIncidentRepository)
    assert isinstance(create_repository("   "), SQLiteIncidentRepository)
    assert isinstance(create_repository("sqlite:///:memory:"), SQLiteIncidentRepository)

    pg_from_standard = create_repository("postgresql://u:p@db:5432/incidentops")
    assert isinstance(pg_from_standard, PostgresIncidentRepository)
    assert isinstance(pg_from_standard, IncidentRepositoryPort)

    pg_from_alias = create_repository("postgres://u:p@db:5432/incidentops")
    assert isinstance(pg_from_alias, PostgresIncidentRepository)
    assert pg_from_alias.dsn == "postgresql://u:p@db:5432/incidentops"

    with pytest.raises(ValueError):
        create_repository("mysql://u:p@db:3306/incidentops")

    store: Dict[str, Dict[str, Any]] = {}
    executed_sql: List[Tuple[str, Any]] = []
    connect_calls: List[Tuple[str, Any, int]] = []

    def _fake_connect(
        dsn: str, row_factory: Any = None, connect_timeout: int = 0
    ) -> _FakePostgresConnection:
        connect_calls.append((dsn, row_factory, connect_timeout))
        return _FakePostgresConnection(store, executed_sql)

    monkeypatch.setattr(psycopg, "connect", _fake_connect)

    open_incident = Incident(
        incident_id="INC-PG-1",
        title="Caída pagos",
        component="payments-gateway",
        severity="P0",
        status="OPEN",
        created_at=datetime(2026, 11, 9, 8, 0, 0),
        recommended_team="Backend-Core",
        duplicate_group_key="payments-gateway:http-502",
    )
    resolved_incident = Incident(
        incident_id="INC-PG-2",
        title="Caída resuelta",
        component="payments-gateway",
        severity="P0",
        status="RESOLVED",
        created_at=datetime(2026, 11, 8, 8, 0, 0),
        resolved_at=datetime(2026, 11, 8, 9, 0, 0),
        recommended_team="Backend-Core",
        duplicate_group_key="payments-gateway:http-502",
    )

    pg_from_standard.save_incident(open_incident)
    pg_from_standard.save_incident(resolved_incident)

    loaded = pg_from_standard.get_incident("INC-PG-1")
    assert loaded == open_incident

    duplicates = pg_from_standard.find_open_duplicates(
        "payments-gateway:http-502", exclude_incident_id="INC-PG-NEW"
    )
    assert [item.incident_id for item in duplicates] == ["INC-PG-1"]

    active_all = pg_from_standard.list_active_incidents()
    active_filtered = pg_from_standard.list_active_incidents("payments-gateway")
    active_empty = pg_from_standard.list_active_incidents("frontend-ui")
    assert [item.incident_id for item in active_all] == ["INC-PG-1"]
    assert [item.incident_id for item in active_filtered] == ["INC-PG-1"]
    assert active_empty == []

    assert pg_from_standard.check_health() is True
    assert all(rf is dict_row and timeout == 3 for _, rf, timeout in connect_calls)

    sql_statements = [sql for sql, _ in executed_sql]
    assert any("ON CONFLICT (incident_id) DO UPDATE" in sql for sql in sql_statements)
    assert any("idx_incidents_dup_key" in sql for sql in sql_statements)
    assert any("VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)" in sql for sql in sql_statements)

    def _failing_connect(*args: Any, **kwargs: Any) -> Any:
        raise psycopg.OperationalError("connection refused")

    monkeypatch.setattr(psycopg, "connect", _failing_connect)
    assert pg_from_standard.check_health() is False


def test_bdd_escenario_4_orquestacion_contenedores_api_y_db() -> None:
    """Escenario 4: Dockerfile, .dockerignore y docker-compose.yml definen api + db."""
    dockerfile = (REPO_ROOT / "Dockerfile").read_text(encoding="utf-8")
    dockerignore = (REPO_ROOT / ".dockerignore").read_text(encoding="utf-8")
    compose = (REPO_ROOT / "docker-compose.yml").read_text(encoding="utf-8")

    assert "FROM python:3.12-slim" in dockerfile
    assert "uv sync --frozen --no-dev" in dockerfile
    assert "uvicorn" in dockerfile
    assert "src.adapters.inbound.api.app:create_app" in dockerfile
    assert "--factory" in dockerfile

    for pattern in (".git/", ".venv/", "__pycache__/", "*.db", ".env"):
        assert pattern in dockerignore

    assert "image: pgvector/pgvector:pg16" in compose
    assert "postgres_data:/var/lib/postgresql/data" in compose
    assert "pg_isready" in compose
    assert "DATABASE_URL: postgresql://" in compose
    assert "@db:5432/" in compose
    assert "condition: service_healthy" in compose
    assert "http://127.0.0.1:8000/health" in compose
