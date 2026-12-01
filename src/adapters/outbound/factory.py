"""Fábrica de repositorios: selecciona el adaptador según `DATABASE_URL`."""

import os
from typing import Optional

from src.adapters.outbound.sqlite_repository import SQLiteIncidentRepository
from src.application.ports import IncidentRepositoryPort

DEFAULT_DATABASE_URL = "sqlite:///:memory:"
SQLITE_PREFIX = "sqlite:///"


def build_repository(database_url: Optional[str] = None) -> IncidentRepositoryPort:
    """Construye el repositorio indicado por `DATABASE_URL` (o por argumento)."""
    url = (
        database_url
        if database_url is not None
        else os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
    )
    if not url.startswith(SQLITE_PREFIX):
        raise ValueError(f"DATABASE_URL no soportada aún: {url}")
    return SQLiteIncidentRepository(db_path=url[len(SQLITE_PREFIX) :])
