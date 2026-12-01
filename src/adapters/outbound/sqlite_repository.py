"""Adaptador secundario SQLite que implementa `IncidentRepositoryPort`.

Migra la persistencia heredada de `src/incident_repository.py` tras el puerto de
aplicación; el dominio sigue sin conocer SQLite (ADR-003).
"""

from datetime import datetime
import sqlite3
from typing import List, Optional

from src.domain.models import Incident
from src.domain.sla_calculator import SLA_POLICY_TABLE

ACTIVE_STATUSES = ("OPEN", "IN_PROGRESS")
OPEN_DUPLICATE_STATUSES = ("OPEN", "IN_PROGRESS", "ESCALATION_REQUIRED")


class SQLiteIncidentRepository:
    """Repositorio SQLite en memoria o en archivo, según `db_path`."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sla_policies (
                severity TEXT PRIMARY KEY,
                max_resolution_minutes INTEGER NOT NULL,
                operates_24x7 INTEGER NOT NULL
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
        self._ensure_columns()
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_incidents_dup_key
            ON incidents (duplicate_group_key, status)
            """
        )
        for rule in SLA_POLICY_TABLE.values():
            cursor.execute(
                """
                INSERT OR REPLACE INTO sla_policies
                (severity, max_resolution_minutes, operates_24x7)
                VALUES (?, ?, ?)
                """,
                (
                    rule.severity,
                    rule.max_resolution_minutes,
                    1 if rule.operates_24x7 else 0,
                ),
            )
        self.conn.commit()

    def _ensure_columns(self) -> None:
        """Añade columnas nuevas si la base heredada las omite (sin ORM)."""
        existing = {
            row["name"]
            for row in self.conn.execute("PRAGMA table_info(incidents)").fetchall()
        }
        for column in ("duplicate_group_key", "recommended_team"):
            if column not in existing:
                self.conn.execute(f"ALTER TABLE incidents ADD COLUMN {column} TEXT")

    @staticmethod
    def _to_incident(row: sqlite3.Row) -> Incident:
        """Mapea una fila a la entidad de dominio."""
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
        self.conn.execute(
            """
            INSERT OR REPLACE INTO incidents
            (incident_id, title, component, severity, status, created_at,
             resolved_at, duplicate_group_key, recommended_team)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                incident.incident_id,
                incident.title,
                incident.component,
                incident.severity,
                incident.status,
                incident.created_at.isoformat(),
                incident.resolved_at.isoformat() if incident.resolved_at else None,
                duplicate_group_key or incident.duplicate_group_key,
                incident.recommended_team,
            ),
        )
        self.conn.commit()

    def get_incident(self, incident_id: str) -> Optional[Incident]:
        row = self.conn.execute(
            "SELECT * FROM incidents WHERE incident_id = ?", (incident_id,)
        ).fetchone()
        return self._to_incident(row) if row is not None else None

    def find_open_duplicates(
        self, duplicate_group_key: str, exclude_incident_id: Optional[str] = None
    ) -> List[Incident]:
        rows = self.conn.execute(
            """
            SELECT * FROM incidents
            WHERE duplicate_group_key = ?
              AND status IN (?, ?, ?)
              AND incident_id != ?
            ORDER BY created_at, incident_id
            """,
            (
                duplicate_group_key,
                *OPEN_DUPLICATE_STATUSES,
                exclude_incident_id or "",
            ),
        ).fetchall()
        return [self._to_incident(row) for row in rows]

    def list_active_incidents(
        self, component_filter: Optional[str] = None
    ) -> List[Incident]:
        rows = self.conn.execute(
            """
            SELECT * FROM incidents
            WHERE status IN (?, ?)
              AND (? IS NULL OR component = ?)
            ORDER BY created_at, incident_id
            """,
            (*ACTIVE_STATUSES, component_filter, component_filter),
        ).fetchall()
        return [self._to_incident(row) for row in rows]

    def check_health(self) -> bool:
        try:
            self.conn.execute("SELECT 1").fetchone()
        except sqlite3.Error:
            return False
        return True
