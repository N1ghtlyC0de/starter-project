"""Fábrica de repositorios: selecciona SQLite o PostgreSQL según `DATABASE_URL`."""

import os
from typing import Optional

from src.adapters.outbound.postgres_repository import PostgresIncidentRepository
from src.adapters.outbound.sqlite_repository import SQLiteIncidentRepository
from src.application.ports import IncidentRepositoryPort
from src.application.services import IncidentService

DEFAULT_DATABASE_URL = "sqlite:///:memory:"
SQLITE_PREFIX = "sqlite:///"
POSTGRESQL_PREFIX = "postgresql://"
POSTGRES_ALIAS_PREFIX = "postgres://"


def create_repository(database_url: Optional[str] = None) -> IncidentRepositoryPort:
    """Construye el repositorio indicado por `DATABASE_URL` (o por argumento)."""
    raw_url = (
        database_url
        if database_url is not None
        else os.environ.get("DATABASE_URL")
    )
    url = raw_url.strip() if raw_url else ""
    if not url:
        url = DEFAULT_DATABASE_URL

    if url.startswith(SQLITE_PREFIX):
        return SQLiteIncidentRepository(db_path=url[len(SQLITE_PREFIX) :])
    if url.startswith(POSTGRESQL_PREFIX):
        return PostgresIncidentRepository(dsn=url)
    if url.startswith(POSTGRES_ALIAS_PREFIX):
        normalized = POSTGRESQL_PREFIX + url[len(POSTGRES_ALIAS_PREFIX) :]
        return PostgresIncidentRepository(dsn=normalized)
    raise ValueError(f"DATABASE_URL no soportada: {url}")


build_repository = create_repository


def create_incident_service(
    database_url: Optional[str] = None,
    repository: Optional[IncidentRepositoryPort] = None,
) -> IncidentService:
    """Construye `IncidentService` con el repositorio dado o resuelto por `DATABASE_URL`."""
    resolved_repository = (
        repository if repository is not None else create_repository(database_url)
    )
    return IncidentService(repository=resolved_repository)
