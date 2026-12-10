"""Corpus semilla aislado para evaluación (ADR-006, Hito 006).

Reutiliza `data/sample_incidents.json` y siembra exactamente los 8 incidentes
canónicos no duplicados en el contenedor aislado `db-eval` (:5433,
`incidentops_eval`), sin tocar jamás la base operativa `db` (:5432).

Se excluyen `INC-1006` (duplicado léxico de `INC-1001`) e `INC-1008` (duplicado
parafraseado de `INC-1003`), reservados como consultas de duplicación del golden
dataset.

`seed_eval_corpus(...)` es inyectable para pruebas offline con dobles en memoria.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, List, Optional

from src.adapters.outbound.factory import create_repository
from src.adapters.outbound.pgvector_semantic_store import (
    PgVectorIncidentSemanticStore,
)
from src.application.ports import (
    IncidentRepositoryPort,
    IncidentSemanticSearchPort,
)
from src.domain.models import Incident

# Raíz del repositorio (este archivo está en <root>/evals/seed_corpus.py).
_REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SAMPLE_PATH = _REPO_ROOT / "data" / "sample_incidents.json"

POSTGRES_PREFIXES = ("postgresql://", "postgres://")

# IDs canónicos sembrados (no duplicados). INC-1006 e INC-1008 quedan fuera.
SEED_INCIDENT_IDS = (
    "INC-1001",
    "INC-1002",
    "INC-1003",
    "INC-1004",
    "INC-1005",
    "INC-1007",
    "INC-1009",
    "INC-1010",
)
EXCLUDED_AS_QUERIES = ("INC-1006", "INC-1008")

# Metadatos canónicos limpios por incidente (coherentes con Semanas 1–3). La
# `duplicate_group_key` de INC-1001 debe ser "payments-gateway:http-502-outage".
CANONICAL_METADATA: dict[str, dict[str, str]] = {
    "INC-1001": {
        "title": "Gateway de pagos devuelve HTTP 502 en transacciones con tarjeta",
        "component": "payments-gateway",
        "severity": "P0",
        "recommended_team": "Backend-Core",
        "duplicate_group_key": "payments-gateway:http-502-outage",
    },
    "INC-1002": {
        "title": "Cuenta personal bloqueada tras intentos fallidos",
        "component": "auth-identity",
        "severity": "P2",
        "recommended_team": "Security-IAM",
        "duplicate_group_key": "auth-identity:account-lockout",
    },
    "INC-1003": {
        "title": "Dashboard de reportes históricos lento con >10k órdenes",
        "component": "reporting-api",
        "severity": "P2",
        "recommended_team": "Backend-Core",
        "duplicate_group_key": "reporting-api:slow-dashboard",
    },
    "INC-1004": {
        "title": "Solicitud estética: color del botón exportar CSV",
        "component": "frontend-ui",
        "severity": "P3",
        "recommended_team": "Backend-Core",
        "duplicate_group_key": "frontend-ui:cosmetic-request",
    },
    "INC-1005": {
        "title": "PostgreSQL primario al 94% de conexiones con timeouts",
        "component": "database-cluster",
        "severity": "P1",
        "recommended_team": "Data-DBA",
        "duplicate_group_key": "database-cluster:connection-pool-saturation",
    },
    "INC-1007": {
        "title": "Fuga entre empresas al alterar company_id en URL de factura PDF",
        "component": "reporting-api",
        "severity": "P0",
        "recommended_team": "Security-IAM",
        "duplicate_group_key": "reporting-api:idor-cross-tenant",
    },
    "INC-1009": {
        "title": "Exportación mensual a Excel lenta pero completa",
        "component": "reporting-api",
        "severity": "P3",
        "recommended_team": "Backend-Core",
        "duplicate_group_key": "reporting-api:slow-export",
    },
    "INC-1010": {
        "title": "Rotación programada de certificado TLS en staging",
        "component": "infra-certificates",
        "severity": "P3",
        "recommended_team": "Platform-SRE",
        "duplicate_group_key": "infra-certificates:tls-rotation",
    },
}


class SeedIncident:
    """Vista inmutable de un incidente semilla con su texto y metadatos canónicos."""

    __slots__ = ("incident_id", "title", "raw_text", "component", "severity",
                 "recommended_team", "duplicate_group_key", "created_at")

    def __init__(self, incident_id: str, raw_text: str, created_at: str) -> None:
        meta = CANONICAL_METADATA[incident_id]
        self.incident_id = incident_id
        self.raw_text = raw_text
        self.title = meta["title"]
        self.component = meta["component"]
        self.severity = meta["severity"]
        self.recommended_team = meta["recommended_team"]
        self.duplicate_group_key = meta["duplicate_group_key"]
        self.created_at = created_at


def load_seed_corpus(sample_path: Optional[Any] = None) -> List[SeedIncident]:
    """Carga los 8 incidentes canónicos, excluyendo INC-1006 e INC-1008."""
    path = Path(sample_path) if sample_path is not None else DEFAULT_SAMPLE_PATH
    records = json.loads(path.read_text(encoding="utf-8"))
    by_id = {rec["id"]: rec for rec in records}
    seeds: List[SeedIncident] = []
    for incident_id in SEED_INCIDENT_IDS:
        rec = by_id[incident_id]
        seeds.append(
            SeedIncident(
                incident_id=incident_id,
                raw_text=rec["raw_text"],
                created_at=rec["created_at"],
            )
        )
    return seeds


def resolve_eval_database_url(env: Optional[dict] = None) -> str:
    """Devuelve `EVAL_DATABASE_URL` tras una guarda de seguridad explícita.

    Exige esquema PostgreSQL, nombre de base terminado en `_eval` y que la URL no
    coincida con `DATABASE_URL` (para no tocar jamás la base operativa).
    """
    source = env if env is not None else os.environ
    raw = (source.get("EVAL_DATABASE_URL") or "").strip()
    if not raw:
        raise ValueError("EVAL_DATABASE_URL no está definida.")
    if not raw.startswith(POSTGRES_PREFIXES):
        raise ValueError(
            "EVAL_DATABASE_URL debe usar un esquema PostgreSQL "
            "(postgresql:// o postgres://)."
        )
    db_name = raw.rsplit("/", 1)[-1].split("?", 1)[0]
    if not db_name.endswith("_eval"):
        raise ValueError(
            "EVAL_DATABASE_URL debe apuntar a una base cuyo nombre termine en "
            f"'_eval' (recibido: '{db_name}')."
        )
    operational = (source.get("DATABASE_URL") or "").strip()
    if operational and raw == operational:
        raise ValueError(
            "EVAL_DATABASE_URL no puede coincidir con DATABASE_URL (base operativa)."
        )
    return raw


def reset_eval_tables(eval_dsn: str) -> None:
    """Trunca `incident_embeddings` e `incidents` en `db-eval` si existen."""
    resolve_eval_database_url({"EVAL_DATABASE_URL": eval_dsn})  # revalida la guarda
    import psycopg

    with psycopg.connect(eval_dsn) as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                DO $$
                BEGIN
                  IF EXISTS (SELECT FROM information_schema.tables
                             WHERE table_name = 'incident_embeddings') THEN
                    EXECUTE 'TRUNCATE TABLE incident_embeddings';
                  END IF;
                  IF EXISTS (SELECT FROM information_schema.tables
                             WHERE table_name = 'incidents') THEN
                    EXECUTE 'TRUNCATE TABLE incidents';
                  END IF;
                END $$;
                """
            )
        conn.commit()


def seed_eval_corpus(
    repository: IncidentRepositoryPort,
    semantic_store: Optional[IncidentSemanticSearchPort] = None,
    sample_path: Optional[Any] = None,
) -> List[str]:
    """Persiste e indexa los 8 incidentes canónicos. Inyectable para pruebas.

    Devuelve los IDs sembrados en orden.
    """
    seeds = load_seed_corpus(sample_path)
    seeded_ids: List[str] = []
    for seed in seeds:
        incident = Incident(
            incident_id=seed.incident_id,
            title=seed.title,
            component=seed.component,
            severity=seed.severity,  # type: ignore[arg-type]
            status="OPEN",
            created_at=datetime.fromisoformat(seed.created_at),
            recommended_team=seed.recommended_team,  # type: ignore[arg-type]
            duplicate_group_key=seed.duplicate_group_key,
        )
        repository.save_incident(
            incident, duplicate_group_key=seed.duplicate_group_key
        )
        if semantic_store is not None:
            semantic_store.index_incident(
                incident_id=seed.incident_id,
                title=seed.title,
                raw_text=seed.raw_text,
                component=seed.component,
                status="OPEN",
            )
        seeded_ids.append(seed.incident_id)
    return seeded_ids


def prepare_eval_environment() -> List[str]:
    """Valida la URL aislada, limpia tablas y siembra el corpus en `db-eval`.

    Instancia el repositorio Postgres y el almacén pgvector sobre `db-eval`. No
    toca jamás la base operativa `db`.
    """
    eval_dsn = resolve_eval_database_url()
    reset_eval_tables(eval_dsn)
    repository = create_repository(eval_dsn)
    semantic_store = PgVectorIncidentSemanticStore(dsn=eval_dsn)
    return seed_eval_corpus(repository, semantic_store=semantic_store)


def main() -> int:
    """Entrada ejecutable: `uv run --env-file .env python -m evals.seed_corpus`."""
    if not (os.environ.get("GEMINI_API_KEY") or "").strip():
        raise SystemExit("GEMINI_API_KEY es obligatoria para generar embeddings.")
    resolve_eval_database_url()  # falla rápido si la URL aislada es inválida
    seeded = prepare_eval_environment()
    print(f"Sembrados {len(seeded)} incidentes en db-eval (incidentops_eval):")
    for incident_id in seeded:
        print(f"  - {incident_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
