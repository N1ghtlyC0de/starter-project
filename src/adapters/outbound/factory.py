"""Fábrica de repositorios: selecciona SQLite o PostgreSQL según `DATABASE_URL`."""

import os
from typing import Optional

from src.adapters.outbound.langgraph_duplicate_detector import (
    HeuristicDuplicateDetector,
    LangGraphDuplicateDetector,
)
from src.adapters.outbound.observability import configure_mlflow_tracing
from src.adapters.outbound.langgraph_triage_agent import (
    LangGraphTriageAgent,
    RuleBasedTriageClassifier,
)
from src.adapters.outbound.pgvector_semantic_store import (
    PgVectorIncidentSemanticStore,
)
from src.adapters.outbound.postgres_repository import PostgresIncidentRepository
from src.adapters.outbound.sqlite_repository import SQLiteIncidentRepository
from src.application.ports import (
    DuplicateDetectorPort,
    IncidentRepositoryPort,
    IncidentSemanticSearchPort,
    TriageClassifierPort,
)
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


def _resolve_database_url(database_url: Optional[str]) -> str:
    raw_url = (
        database_url
        if database_url is not None
        else os.environ.get("DATABASE_URL")
    )
    url = raw_url.strip() if raw_url else ""
    return url or DEFAULT_DATABASE_URL


def _is_postgresql(url: str) -> bool:
    return url.startswith(POSTGRESQL_PREFIX) or url.startswith(POSTGRES_ALIAS_PREFIX)


def _normalize_postgres_dsn(url: str) -> str:
    if url.startswith(POSTGRES_ALIAS_PREFIX):
        return POSTGRESQL_PREFIX + url[len(POSTGRES_ALIAS_PREFIX) :]
    return url


def create_incident_service(
    database_url: Optional[str] = None,
    repository: Optional[IncidentRepositoryPort] = None,
) -> IncidentService:
    """Construye `IncidentService` cableando persistencia, búsqueda semántica y agente.

    - PostgreSQL + `GEMINI_API_KEY`: repositorio Postgres, almacén pgvector y agente
      de duplicados LangGraph (con fallback heurístico interno).
    - Resto (clave ausente o SQLite): detector heurístico determinista, sin almacén
      semántico (la búsqueda semántica queda deshabilitada hasta configurarla).

    Activa (de forma idempotente y opt-in) la trazabilidad MLflow antes de cablear
    los agentes: con `MLFLOW_TRACING_ENABLED=false` es un no-op que no importa mlflow.
    """
    configure_mlflow_tracing()
    has_gemini_key = bool((os.environ.get("GEMINI_API_KEY") or "").strip())

    if repository is not None:
        triage_classifier: TriageClassifierPort = (
            LangGraphTriageAgent()
            if has_gemini_key
            else RuleBasedTriageClassifier(strategy="heuristic")
        )
        return IncidentService(
            repository=repository, triage_classifier=triage_classifier
        )

    url = _resolve_database_url(database_url)
    resolved_repository = create_repository(url)

    semantic_store: Optional[IncidentSemanticSearchPort] = None
    duplicate_detector: Optional[DuplicateDetectorPort] = None
    triage_classifier = RuleBasedTriageClassifier(strategy="heuristic")

    if _is_postgresql(url) and has_gemini_key:
        semantic_store = PgVectorIncidentSemanticStore(
            dsn=_normalize_postgres_dsn(url)
        )
        duplicate_detector = LangGraphDuplicateDetector(
            semantic_store=semantic_store, repo=resolved_repository
        )
    else:
        duplicate_detector = HeuristicDuplicateDetector(resolved_repository)

    if has_gemini_key:
        triage_classifier = LangGraphTriageAgent(semantic_store=semantic_store)

    return IncidentService(
        repository=resolved_repository,
        semantic_store=semantic_store,
        duplicate_detector=duplicate_detector,
        triage_classifier=triage_classifier,
    )
