"""Adaptador secundario de búsqueda semántica sobre pgvector (ADR-004).

Implementa `IncidentSemanticSearchPort` con `psycopg` + `pgvector` y embeddings de
Google Generative AI. El dominio y la aplicación permanecen desacoplados: solo este
adaptador outbound conoce PostgreSQL, pgvector y el cliente de embeddings.
"""

import os
from typing import Any, List, Optional

import psycopg
from pgvector.psycopg import register_vector

from src.domain.models import SimilarIncidentMatch

OPEN_STATUSES = ("OPEN", "IN_PROGRESS", "ESCALATION_REQUIRED")
EMBEDDING_DIMENSIONS = 768
DEFAULT_EMBEDDING_MODEL = "gemini-embedding-001"
SNIPPET_MAX_CHARS = 280


def _build_default_embeddings() -> Any:
    """Construye el cliente de embeddings de Google a partir de `GEMINI_API_KEY`."""
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        raise RuntimeError(
            "El almacén semántico requiere GEMINI_API_KEY para generar embeddings."
        )
    model = os.environ.get("GEMINI_EMBEDDING_MODEL") or DEFAULT_EMBEDDING_MODEL
    return GoogleGenerativeAIEmbeddings(
        model=model,
        output_dimensionality=EMBEDDING_DIMENSIONS,
        google_api_key=api_key,
    )


class PgVectorIncidentSemanticStore:
    """Almacén semántico de incidentes basado en pgvector con índice HNSW coseno."""

    def __init__(self, dsn: str, embeddings: Optional[Any] = None) -> None:
        self.dsn = dsn
        self._embeddings = embeddings
        self._schema_initialized = False

    @property
    def embeddings(self) -> Any:
        """Instancia perezosa del cliente de embeddings (evita requerir la clave sin uso)."""
        if self._embeddings is None:
            self._embeddings = _build_default_embeddings()
        return self._embeddings

    def _connect(self) -> Any:
        return psycopg.connect(self.dsn)

    def _ensure_schema(self, conn: Any) -> None:
        if self._schema_initialized:
            return
        with conn.cursor() as cursor:
            cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conn.commit()
        register_vector(conn)
        with conn.cursor() as cursor:
            cursor.execute(
                f"""
                CREATE TABLE IF NOT EXISTS incident_embeddings (
                    incident_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    raw_text TEXT NOT NULL,
                    component TEXT NOT NULL,
                    status TEXT NOT NULL,
                    embedding vector({EMBEDDING_DIMENSIONS}) NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_incident_embeddings_hnsw
                ON incident_embeddings
                USING hnsw (embedding vector_cosine_ops)
                """
            )
        conn.commit()
        self._schema_initialized = True

    def _embed(self, text: str) -> List[float]:
        return list(self.embeddings.embed_query(text))

    @staticmethod
    def _snippet(raw_text: str) -> str:
        collapsed = " ".join(raw_text.split())
        if len(collapsed) <= SNIPPET_MAX_CHARS:
            return collapsed
        return collapsed[: SNIPPET_MAX_CHARS - 1].rstrip() + "…"

    def index_incident(
        self,
        incident_id: str,
        title: str,
        raw_text: str,
        component: str,
        status: str,
    ) -> None:
        """Indexa o reemplaza el embedding del incidente (upsert idempotente)."""
        vector = self._embed(f"{title}\n{raw_text}")
        with self._connect() as conn:
            self._ensure_schema(conn)
            register_vector(conn)
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO incident_embeddings
                    (incident_id, title, raw_text, component, status, embedding)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (incident_id) DO UPDATE SET
                        title = EXCLUDED.title,
                        raw_text = EXCLUDED.raw_text,
                        component = EXCLUDED.component,
                        status = EXCLUDED.status,
                        embedding = EXCLUDED.embedding
                    """,
                    (incident_id, title, raw_text, component, status, vector),
                )
            conn.commit()

    def search_similar(
        self,
        query_text: str,
        limit: int = 5,
        only_open: bool = True,
        exclude_incident_id: Optional[str] = None,
        min_similarity: float = 0.45,
    ) -> List[SimilarIncidentMatch]:
        """Devuelve los incidentes más cercanos al texto de consulta por coseno."""
        vector = self._embed(query_text)
        clauses: List[str] = ["(1 - (embedding <=> %s::vector)) >= %s"]
        where_params: List[Any] = [vector, min_similarity]
        if only_open:
            placeholders = ", ".join(["%s"] * len(OPEN_STATUSES))
            clauses.append(f"status IN ({placeholders})")
            where_params.extend(OPEN_STATUSES)
        if exclude_incident_id:
            clauses.append("incident_id != %s")
            where_params.append(exclude_incident_id)
        where = " AND ".join(clauses)

        # Orden de parámetros: SELECT (<=>), WHERE(...), ORDER BY (<=>), LIMIT.
        params: List[Any] = [vector, *where_params, vector, limit]

        with self._connect() as conn:
            self._ensure_schema(conn)
            register_vector(conn)
            with conn.cursor() as cursor:
                cursor.execute(
                    f"""
                    SELECT incident_id, title, component, status, raw_text,
                           1 - (embedding <=> %s::vector) AS similarity_score
                    FROM incident_embeddings
                    WHERE {where}
                    ORDER BY embedding <=> %s::vector
                    LIMIT %s
                    """,
                    params,
                )
                rows = cursor.fetchall()

        return [
            SimilarIncidentMatch(
                incident_id=row[0],
                title=row[1],
                component=row[2],
                status=row[3],
                similarity_score=float(row[5]),
                snippet=self._snippet(row[4]),
            )
            for row in rows
        ]
