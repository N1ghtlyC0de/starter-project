"""Adaptador secundario PostgreSQL que implementa `IncidentRepositoryPort`.

Usa `psycopg` como driver ligero sin ORM (ADR-004) y mantiene el dominio y la capa
de aplicación desacoplados del motor relacional (ADR-003).
"""

from datetime import datetime
from typing import Any, List, Mapping, Optional

import psycopg
from psycopg.rows import dict_row

from src.domain.models import Incident
from src.domain.sla_calculator import SLA_POLICY_TABLE

ACTIVE_STATUSES = ("OPEN", "IN_PROGRESS")
OPEN_DUPLICATE_STATUSES = ("OPEN", "IN_PROGRESS", "ESCALATION_REQUIRED")
DEFAULT_CONNECT_TIMEOUT = 3


class PostgresIncidentRepository:
    """Repositorio PostgreSQL con SQL parametrizado e inicialización idempotente."""

    def __init__(
        self, dsn: str, connect_timeout: int = DEFAULT_CONNECT_TIMEOUT
    ) -> None:
        self.dsn = dsn
        self.connect_timeout = connect_timeout
        self._schema_initialized = False

    def _connect(self) -> Any:
        return psycopg.connect(
            self.dsn,
            row_factory=dict_row,
            connect_timeout=self.connect_timeout,
        )

    def _init_schema(self, conn: Any) -> None:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS sla_policies (
                    severity TEXT PRIMARY KEY,
                    max_resolution_minutes INTEGER NOT NULL,
                    operates_24x7 BOOLEAN NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS incidents (
                    incident_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    component TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    resolved_at TEXT,
                    duplicate_group_key TEXT,
                    recommended_team TEXT
                )
                """
            )
            cursor.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_incidents_dup_key
                ON incidents (duplicate_group_key, status)
                """
            )
            cursor.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_incidents_status_component
                ON incidents (status, component)
                """
            )
            for rule in SLA_POLICY_TABLE.values():
                cursor.execute(
                    """
                    INSERT INTO sla_policies
                    (severity, max_resolution_minutes, operates_24x7)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (severity) DO UPDATE SET
                        max_resolution_minutes = EXCLUDED.max_resolution_minutes,
                        operates_24x7 = EXCLUDED.operates_24x7
                    """,
                    (
                        rule.severity,
                        rule.max_resolution_minutes,
                        rule.operates_24x7,
                    ),
                )
        self._schema_initialized = True

    def _ensure_schema(self, conn: Any) -> None:
        if not self._schema_initialized:
            self._init_schema(conn)

    def init_schema(self) -> None:
        """Inicializa tablas, índices y políticas SLA de forma idempotente."""
        with self._connect() as conn:
            self._init_schema(conn)

    @staticmethod
    def _to_incident(row: Mapping[str, Any]) -> Incident:
        """Mapea una fila diccionario a la entidad de dominio."""
        return Incident(
            incident_id=row["incident_id"],
            title=row["title"],
            component=row["component"],
            severity=row["severity"],
            status=row["status"],
            created_at=datetime.fromisoformat(row["created_at"]),
            resolved_at=(
                datetime.fromisoformat(row["resolved_at"])
                if row["resolved_at"]
                else None
            ),
            recommended_team=row["recommended_team"],
            duplicate_group_key=row["duplicate_group_key"],
        )

    def save_incident(
        self, incident: Incident, duplicate_group_key: Optional[str] = None
    ) -> None:
        with self._connect() as conn:
            self._ensure_schema(conn)
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO incidents
                    (incident_id, title, component, severity, status, created_at,
                     resolved_at, duplicate_group_key, recommended_team)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (incident_id) DO UPDATE SET
                        title = EXCLUDED.title,
                        component = EXCLUDED.component,
                        severity = EXCLUDED.severity,
                        status = EXCLUDED.status,
                        created_at = EXCLUDED.created_at,
                        resolved_at = EXCLUDED.resolved_at,
                        duplicate_group_key = EXCLUDED.duplicate_group_key,
                        recommended_team = EXCLUDED.recommended_team
                    """,
                    (
                        incident.incident_id,
                        incident.title,
                        incident.component,
                        incident.severity,
                        incident.status,
                        incident.created_at.isoformat(),
                        (
                            incident.resolved_at.isoformat()
                            if incident.resolved_at
                            else None
                        ),
                        duplicate_group_key or incident.duplicate_group_key,
                        incident.recommended_team,
                    ),
                )

    def get_incident(self, incident_id: str) -> Optional[Incident]:
        with self._connect() as conn:
            self._ensure_schema(conn)
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM incidents WHERE incident_id = %s",
                    (incident_id,),
                )
                row = cursor.fetchone()
        return self._to_incident(row) if row is not None else None

    def find_open_duplicates(
        self, duplicate_group_key: str, exclude_incident_id: Optional[str] = None
    ) -> List[Incident]:
        with self._connect() as conn:
            self._ensure_schema(conn)
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM incidents
                    WHERE duplicate_group_key = %s
                      AND status IN (%s, %s, %s)
                      AND incident_id != %s
                    ORDER BY created_at, incident_id
                    """,
                    (
                        duplicate_group_key,
                        *OPEN_DUPLICATE_STATUSES,
                        exclude_incident_id or "",
                    ),
                )
                rows = cursor.fetchall()
        return [self._to_incident(row) for row in rows]

    def list_active_incidents(
        self, component_filter: Optional[str] = None
    ) -> List[Incident]:
        with self._connect() as conn:
            self._ensure_schema(conn)
            with conn.cursor() as cursor:
                if component_filter is not None:
                    cursor.execute(
                        """
                        SELECT * FROM incidents
                        WHERE status IN (%s, %s)
                          AND component = %s
                        ORDER BY created_at, incident_id
                        """,
                        (*ACTIVE_STATUSES, component_filter),
                    )
                else:
                    cursor.execute(
                        """
                        SELECT * FROM incidents
                        WHERE status IN (%s, %s)
                        ORDER BY created_at, incident_id
                        """,
                        ACTIVE_STATUSES,
                    )
                rows = cursor.fetchall()
        return [self._to_incident(row) for row in rows]

    def check_health(self) -> bool:
        try:
            with self._connect() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    cursor.fetchone()
        except psycopg.Error:
            return False
        return True
