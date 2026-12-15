"""Pruebas OFFLINE de Semana 3 Bloque 2: pgvector + agente LangGraph de duplicados.

No requieren Docker ni llamadas reales a Google/Gemini: usan un almacén semántico
en memoria (coseno de bolsa de palabras) y un LLM falso determinista.
"""

import math
import subprocess
import sys
from datetime import datetime
from typing import Any, List, Optional

import pytest

from src.adapters.inbound import mcp_server
from src.adapters.outbound.langgraph_duplicate_detector import (
    STRATEGY_HEURISTIC_FALLBACK,
    STRATEGY_SEMANTIC_LLM,
    STRATEGY_SEMANTIC_SHORT_CIRCUIT,
    LangGraphDuplicateDetector,
)
from src.adapters.outbound.sqlite_repository import SQLiteIncidentRepository
from src.application.ports import (
    DuplicateDetectorPort,
    IncidentSemanticSearchPort,
)
from src.application.services import IncidentService
from src.domain.models import Incident, SimilarIncidentMatch

# --- Dobles de prueba --------------------------------------------------------


def _tokenize(text: str) -> List[str]:
    return [tok for tok in text.lower().replace("\n", " ").split() if tok]


def _cosine(a: str, b: str) -> float:
    ta, tb = _tokenize(a), _tokenize(b)
    if not ta or not tb:
        return 0.0
    vocab = set(ta) | set(tb)
    va = {w: ta.count(w) for w in vocab}
    vb = {w: tb.count(w) for w in vocab}
    dot = sum(va[w] * vb[w] for w in vocab)
    na = math.sqrt(sum(v * v for v in va.values()))
    nb = math.sqrt(sum(v * v for v in vb.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


class InMemorySemanticStore:
    """Almacén semántico falso con coseno de bolsa de palabras (sin red)."""

    OPEN = {"OPEN", "IN_PROGRESS", "ESCALATION_REQUIRED"}

    def __init__(self) -> None:
        self._docs: dict[str, dict[str, Any]] = {}

    def index_incident(
        self,
        incident_id: str,
        title: str,
        raw_text: str,
        component: str,
        status: str,
    ) -> None:
        self._docs[incident_id] = {
            "title": title,
            "raw_text": raw_text,
            "component": component,
            "status": status,
            "text": f"{title}\n{raw_text}",
        }

    def search_similar(
        self,
        query_text: str,
        limit: int = 5,
        only_open: bool = True,
        exclude_incident_id: Optional[str] = None,
        min_similarity: float = 0.45,
    ) -> List[SimilarIncidentMatch]:
        scored: List[SimilarIncidentMatch] = []
        for iid, doc in self._docs.items():
            if iid == exclude_incident_id:
                continue
            if only_open and doc["status"] not in self.OPEN:
                continue
            score = _cosine(query_text, doc["text"])
            if score < min_similarity:
                continue
            scored.append(
                SimilarIncidentMatch(
                    incident_id=iid,
                    title=doc["title"],
                    component=doc["component"],
                    status=doc["status"],
                    similarity_score=score,
                    snippet=doc["raw_text"][:280],
                )
            )
        scored.sort(key=lambda m: m.similarity_score, reverse=True)
        return scored[:limit]


def _prompt_to_text(prompt: Any) -> str:
    """Normaliza el prompt a texto plano, aceptando str o lista de mensajes.

    El detector real (tras el endurecimiento V2) invoca con [SystemMessage,
    HumanMessage]; este doble reconstruye el texto concatenando los `content`.
    """
    if isinstance(prompt, str):
        return prompt
    parts: List[str] = []
    for msg in prompt:
        content = getattr(msg, "content", msg)
        parts.append(content if isinstance(content, str) else str(content))
    return "\n".join(parts)


class _FakeStructured:
    """Captura la salida estructurada tras resolver un prompt determinista."""

    def __init__(self, decide: Any, schema: Any) -> None:
        self._decide = decide
        self._schema = schema

    def invoke(self, prompt: Any) -> Any:
        duplicate_of, rationale = self._decide(_prompt_to_text(prompt))
        return self._schema(duplicate_of=duplicate_of, rationale=rationale)


class FakeLLM:
    """LLM falso: `with_structured_output` devuelve un decisor determinista."""

    def __init__(self, decide: Any) -> None:
        self._decide = decide

    def with_structured_output(self, schema: Any) -> _FakeStructured:
        return _FakeStructured(self._decide, schema)


class ExplodingStore:
    """Almacén semántico que falla siempre (para probar el fallback)."""

    def index_incident(self, *args: Any, **kwargs: Any) -> None:
        raise RuntimeError("almacén semántico caído")

    def search_similar(self, *args: Any, **kwargs: Any) -> List[SimilarIncidentMatch]:
        raise RuntimeError("almacén semántico caído")


def _marker_decider(marker: str) -> Any:
    """Decisor: marca duplicados los IDs cuyo bloque candidato contiene `marker`."""

    def decide(prompt: str) -> tuple[List[str], str]:
        import re as _re

        dupes: List[str] = []
        # Tras el endurecimiento V2, cada candidato llega como un bloque XML
        # <untrusted_similar_incident id="INC-...">...</untrusted_similar_incident>.
        block_re = _re.compile(
            r'<untrusted_similar_incident\s+id="([^"]+)"[^>]*>(.*?)'
            r"</untrusted_similar_incident>",
            _re.DOTALL,
        )
        matched_blocks = block_re.findall(prompt)
        if matched_blocks:
            for incident_id, body in matched_blocks:
                if marker in body:
                    dupes.append(incident_id)
        else:
            # Compatibilidad con el formato de lista plana "- INC-... marker".
            for line in prompt.splitlines():
                stripped = line.strip()
                if stripped.startswith("- INC-") and marker in stripped:
                    dupes.append(stripped[2:].split(" ", 1)[0])
        return dupes, f"Coincidencia por marcador '{marker}'."

    return decide


REDIS_OOM = (
    "Redis cache de sesiones agota memoria used memory supera maxmemory "
    "devuelve OOM al escribir marcador-oom."
)
REDIS_OOM_PARAPHRASE = (
    "Redis cache de sesiones agota memoria used memory supera maxmemory "
    "rechaza escrituras por OOM marcador-oom."
)
# Mismo vocabulario de Redis/cache/memoria (alta similitud) pero distinto marcador:
# el LLM falso NO lo marcará como duplicado (falso positivo semántico).
REDIS_LATENCY = (
    "Redis cache de sesiones agota memoria used memory supera maxmemory "
    "rechaza escrituras por latencia marcador-latencia."
)


# --- Pruebas -----------------------------------------------------------------


def test_ruff_boundaries_green() -> None:
    """ruff no reporta violaciones de fronteras hexagonales en `src/`."""
    completed = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "src/"],
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr


def test_positive_paraphrased_duplicate_detected() -> None:
    """Un duplicado parafraseado (INC-3101 vs INC-3102) se detecta vía el agente."""
    repo = SQLiteIncidentRepository()
    store = InMemorySemanticStore()
    store.index_incident(
        "INC-3101", "Redis sin memoria", REDIS_OOM, "database-cluster", "OPEN"
    )
    detector = LangGraphDuplicateDetector(
        semantic_store=store,
        repo=repo,
        llm_factory=lambda: FakeLLM(_marker_decider("marcador-oom")),
    )

    result = detector.detect_open_duplicates(
        incident_id="INC-3102",
        title="Cache Redis agota memoria",
        raw_text=REDIS_OOM_PARAPHRASE,
        duplicate_group_key="database-cluster:redis-oom",
    )
    assert result.is_duplicate is True
    assert result.duplicate_of == ["INC-3101"]
    assert result.strategy == STRATEGY_SEMANTIC_LLM
    assert "INC-3101" in result.candidate_ids


def test_semantic_false_positive_rejected_by_llm() -> None:
    """Dos incidentes Redis distintos: alta similitud pero el LLM los descarta."""
    repo = SQLiteIncidentRepository()
    store = InMemorySemanticStore()
    store.index_incident(
        "INC-3201", "Redis latencia alta", REDIS_LATENCY, "database-cluster", "OPEN"
    )
    # El decisor solo marca duplicados por 'marcador-oom'; este candidato no lo tiene.
    detector = LangGraphDuplicateDetector(
        semantic_store=store,
        repo=repo,
        llm_factory=lambda: FakeLLM(_marker_decider("marcador-oom")),
    )

    result = detector.detect_open_duplicates(
        incident_id="INC-3202",
        title="Cache Redis agota memoria",
        raw_text=REDIS_OOM_PARAPHRASE,
        duplicate_group_key="database-cluster:redis-oom",
    )
    assert result.candidate_ids == ["INC-3201"]  # recuperado por similitud
    assert result.is_duplicate is False  # pero rechazado por el LLM
    assert result.duplicate_of == []
    assert result.strategy == STRATEGY_SEMANTIC_LLM


def test_short_circuit_without_candidates_skips_llm() -> None:
    """Sin candidatos semánticos: short-circuit sin invocar el LLM (0 llamadas)."""
    repo = SQLiteIncidentRepository()
    store = InMemorySemanticStore()  # vacío

    def _boom() -> Any:
        raise AssertionError("el LLM no debe invocarse sin candidatos")

    detector = LangGraphDuplicateDetector(
        semantic_store=store, repo=repo, llm_factory=_boom
    )
    result = detector.detect_open_duplicates(
        incident_id="INC-9001",
        title="Incidente aislado",
        raw_text="Un problema único sin precedentes marcador-unico.",
        duplicate_group_key="frontend-ui:render",
    )
    assert result.is_duplicate is False
    assert result.strategy == STRATEGY_SEMANTIC_SHORT_CIRCUIT
    assert result.candidate_ids == []


def test_store_failure_falls_back_to_heuristic() -> None:
    """Si el almacén semántico falla, el grafo cae al detector heurístico."""
    repo = SQLiteIncidentRepository()
    repo.save_incident(
        Incident(
            incident_id="INC-7001",
            title="Pagos 502",
            component="payments-gateway",
            severity="P0",
            status="OPEN",
            created_at=datetime(2026, 11, 9, 8, 0, 0),
            duplicate_group_key="payments-gateway:http-502",
        ),
        duplicate_group_key="payments-gateway:http-502",
    )
    detector = LangGraphDuplicateDetector(
        semantic_store=ExplodingStore(),
        repo=repo,
        llm_factory=lambda: FakeLLM(_marker_decider("x")),
    )
    result = detector.detect_open_duplicates(
        incident_id="INC-7002",
        title="Pagos caídos otra vez",
        raw_text="502 en pagos",
        duplicate_group_key="payments-gateway:http-502",
    )
    assert result.strategy == STRATEGY_HEURISTIC_FALLBACK
    assert result.is_duplicate is True
    assert result.duplicate_of == ["INC-7001"]


def test_llm_failure_during_verify_falls_back_to_heuristic() -> None:
    """Si el LLM lanza durante la verificación, se cae al heurístico automáticamente."""
    repo = SQLiteIncidentRepository()
    repo.save_incident(
        Incident(
            incident_id="INC-8001",
            title="Redis OOM",
            component="database-cluster",
            severity="P1",
            status="OPEN",
            created_at=datetime(2026, 11, 9, 8, 0, 0),
            duplicate_group_key="database-cluster:redis-oom",
        ),
        duplicate_group_key="database-cluster:redis-oom",
    )
    store = InMemorySemanticStore()
    store.index_incident(
        "INC-8001", "Redis OOM", REDIS_OOM, "database-cluster", "OPEN"
    )

    def _timeout_llm() -> Any:
        raise TimeoutError("el proveedor LLM no respondió")

    detector = LangGraphDuplicateDetector(
        semantic_store=store, repo=repo, llm_factory=_timeout_llm
    )
    result = detector.detect_open_duplicates(
        incident_id="INC-8002",
        title="Cache Redis sin memoria",
        raw_text=REDIS_OOM_PARAPHRASE,
        duplicate_group_key="database-cluster:redis-oom",
    )
    assert result.strategy == STRATEGY_HEURISTIC_FALLBACK
    assert result.is_duplicate is True
    assert result.duplicate_of == ["INC-8001"]


def test_adapters_satisfy_duplicate_detector_port() -> None:
    """Los detectores implementan el puerto en tiempo de ejecución (runtime_checkable)."""
    repo = SQLiteIncidentRepository()
    store = InMemorySemanticStore()
    assert isinstance(
        LangGraphDuplicateDetector(semantic_store=store, repo=repo),
        DuplicateDetectorPort,
    )


def test_in_memory_store_satisfies_semantic_search_port() -> None:
    """El doble en memoria cumple el puerto de búsqueda semántica."""
    assert isinstance(InMemorySemanticStore(), IncidentSemanticSearchPort)


def test_mcp_create_and_search_similar_incidents(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Invocación directa de mcp_server.create_incident y search_similar_incidents."""
    repo = SQLiteIncidentRepository()
    store = InMemorySemanticStore()
    detector = LangGraphDuplicateDetector(
        semantic_store=store,
        repo=repo,
        llm_factory=lambda: FakeLLM(_marker_decider("marcador-oom")),
    )
    service = IncidentService(
        repository=repo, semantic_store=store, duplicate_detector=detector
    )
    monkeypatch.setattr(mcp_server, "service", service)

    created = mcp_server.create_incident(
        title="Redis sin memoria",
        raw_text=REDIS_OOM,
        incident_id="INC-3101",
        created_at="2026-11-09T08:00:00",
    )
    assert created["incident_id"] == "INC-3101"
    assert created["is_duplicate"] is False

    dup = mcp_server.create_incident(
        title="Cache Redis agota memoria",
        raw_text=REDIS_OOM_PARAPHRASE,
        incident_id="INC-3102",
        created_at="2026-11-09T08:30:00",
    )
    assert dup["is_duplicate"] is True
    assert dup["duplicate_of"] == "INC-3101"

    found = mcp_server.search_similar_incidents(query=REDIS_OOM, limit=5)
    assert found["total"] >= 1
    ids = {match["incident_id"] for match in found["matches"]}
    assert "INC-3101" in ids
    first = found["matches"][0]
    # Tras el endurecimiento V3, cada coincidencia incluye además la advertencia de
    # contenido externo no confiable (`untrusted_content_warning`).
    assert set(first.keys()) == {
        "incident_id",
        "title",
        "component",
        "status",
        "similarity_score",
        "snippet",
        "untrusted_content_warning",
    }

    with pytest.raises(Exception):
        mcp_server.search_similar_incidents(query="   ", limit=5)
    with pytest.raises(Exception):
        mcp_server.search_similar_incidents(query="redis", limit=0)
