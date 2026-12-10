"""Adaptadores secundarios de detección de duplicados (ADR-004).

- `HeuristicDuplicateDetector`: determinista, usa `duplicate_group_key` sobre el
  repositorio. Es el fallback y no requiere red ni LLM.
- `LangGraphDuplicateDetector`: orquesta recuperación semántica + verificación con
  LLM mediante un `StateGraph` de LangGraph, con short-circuit y fallback automático.

Solo este adaptador outbound conoce LangGraph y el cliente LLM; el dominio y la
aplicación permanecen desacoplados (ADR-003).
"""

import os
import sys
from typing import Any, Callable, List, Optional, TypedDict

from langgraph.graph import END, StateGraph

from src.application.ports import (
    DuplicateDetectorPort,
    IncidentRepositoryPort,
    IncidentSemanticSearchPort,
)
from src.domain.models import DuplicateDetectionResult, SimilarIncidentMatch

DEFAULT_CHAT_MODEL = "gemini-3.5-flash-lite"
RETRIEVAL_LIMIT = 5
RETRIEVAL_MIN_SIMILARITY = 0.50

STRATEGY_HEURISTIC = "heuristic"
STRATEGY_HEURISTIC_FALLBACK = "heuristic_fallback"
STRATEGY_SEMANTIC_SHORT_CIRCUIT = "semantic_short_circuit"
STRATEGY_SEMANTIC_LLM = "semantic_llm"


class HeuristicDuplicateDetector:
    """Detector determinista basado en la clave de agrupación de duplicados."""

    def __init__(self, repo: IncidentRepositoryPort) -> None:
        self._repo = repo

    def detect_open_duplicates(
        self,
        incident_id: str,
        title: str,
        raw_text: str,
        duplicate_group_key: str,
    ) -> DuplicateDetectionResult:
        """Busca incidentes abiertos con la misma clave y señala el más antiguo."""
        duplicates = self._repo.find_open_duplicates(
            duplicate_group_key, exclude_incident_id=incident_id
        )
        candidate_ids = [item.incident_id for item in duplicates]
        if not duplicates:
            return DuplicateDetectionResult(
                is_duplicate=False,
                duplicate_of=[],
                strategy=STRATEGY_HEURISTIC,
                rationale=(
                    "No hay incidentes abiertos con la clave de duplicados "
                    f"'{duplicate_group_key}'."
                ),
                candidate_ids=[],
            )
        oldest = min(duplicates, key=lambda item: (item.created_at, item.incident_id))
        return DuplicateDetectionResult(
            is_duplicate=True,
            duplicate_of=[oldest.incident_id],
            strategy=STRATEGY_HEURISTIC,
            rationale=(
                f"Duplicado abierto por clave '{duplicate_group_key}'; "
                f"referencia al más antiguo {oldest.incident_id}."
            ),
            candidate_ids=candidate_ids,
        )


class _DedupState(TypedDict, total=False):
    """Estado tipado que fluye por el grafo de detección de duplicados."""

    incident_id: str
    title: str
    raw_text: str
    duplicate_group_key: str
    candidates: List[SimilarIncidentMatch]
    store_error: bool
    result: DuplicateDetectionResult


def _default_llm_factory() -> Any:
    """Construye el cliente de chat de Google con salida estructurada."""
    from langchain_google_genai import ChatGoogleGenerativeAI

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        raise RuntimeError("La verificación con LLM requiere GEMINI_API_KEY.")
    model = os.environ.get("GEMINI_MODEL") or DEFAULT_CHAT_MODEL
    return ChatGoogleGenerativeAI(model=model, google_api_key=api_key, temperature=0)


class LangGraphDuplicateDetector:
    """Detecta duplicados combinando recuperación semántica y verificación con LLM."""

    def __init__(
        self,
        semantic_store: IncidentSemanticSearchPort,
        repo: IncidentRepositoryPort,
        llm_factory: Optional[Callable[[], Any]] = None,
    ) -> None:
        self._store = semantic_store
        self._repo = repo
        self._heuristic = HeuristicDuplicateDetector(repo)
        self._llm_factory = llm_factory or _default_llm_factory
        self._graph = self._build_graph()

    def _build_graph(self) -> Any:
        graph = StateGraph(_DedupState)
        graph.add_node("retrieve_candidates", self._retrieve_candidates)
        graph.add_node("verify_duplicates", self._verify_duplicates)
        graph.add_node("short_circuit", self._short_circuit)
        graph.add_node("fallback_heuristic", self._fallback_heuristic)
        graph.set_entry_point("retrieve_candidates")
        graph.add_conditional_edges(
            "retrieve_candidates",
            self._route_after_retrieval,
            {
                "fallback_heuristic": "fallback_heuristic",
                "verify_duplicates": "verify_duplicates",
                "short_circuit": "short_circuit",
            },
        )
        graph.add_edge("verify_duplicates", END)
        graph.add_edge("short_circuit", END)
        graph.add_edge("fallback_heuristic", END)
        return graph.compile()

    # --- Nodos -----------------------------------------------------------------

    def _retrieve_candidates(self, state: _DedupState) -> _DedupState:
        query = f"{state['title']}\n{state['raw_text']}"
        try:
            candidates = self._store.search_similar(
                query,
                limit=RETRIEVAL_LIMIT,
                only_open=True,
                exclude_incident_id=state["incident_id"],
                min_similarity=RETRIEVAL_MIN_SIMILARITY,
            )
            return {"candidates": candidates, "store_error": False}
        except Exception as exc:  # noqa: BLE001 — la causa se registra y se cae a fallback.
            print(
                f"[dedup] fallo del almacén semántico: {exc!r}",
                file=sys.stderr,
            )
            return {"candidates": [], "store_error": True}

    def _route_after_retrieval(self, state: _DedupState) -> str:
        if state.get("store_error"):
            return "fallback_heuristic"
        if not state.get("candidates"):
            return "short_circuit"
        return "verify_duplicates"

    def _short_circuit(self, state: _DedupState) -> _DedupState:
        return {
            "result": DuplicateDetectionResult(
                is_duplicate=False,
                duplicate_of=[],
                strategy=STRATEGY_SEMANTIC_SHORT_CIRCUIT,
                rationale="Sin candidatos semánticos por encima del umbral.",
                candidate_ids=[],
            )
        }

    def _verify_duplicates(self, state: _DedupState) -> _DedupState:
        candidates = state["candidates"]
        candidate_ids = [c.incident_id for c in candidates]
        try:
            verdict = self._invoke_llm(
                state["title"], state["raw_text"], candidates
            )
        except Exception as exc:  # noqa: BLE001 — timeout/clave/formato -> fallback.
            print(
                f"[dedup] fallo de verificación LLM: {exc!r}",
                file=sys.stderr,
            )
            return self._fallback_heuristic(state)

        duplicate_of = [
            cid for cid in verdict.duplicate_of if cid in candidate_ids
        ]
        is_duplicate = bool(duplicate_of)
        return {
            "result": DuplicateDetectionResult(
                is_duplicate=is_duplicate,
                duplicate_of=duplicate_of,
                strategy=STRATEGY_SEMANTIC_LLM,
                rationale=verdict.rationale,
                candidate_ids=candidate_ids,
            )
        }

    def _fallback_heuristic(self, state: _DedupState) -> _DedupState:
        base = self._heuristic.detect_open_duplicates(
            incident_id=state["incident_id"],
            title=state["title"],
            raw_text=state["raw_text"],
            duplicate_group_key=state["duplicate_group_key"],
        )
        return {
            "result": DuplicateDetectionResult(
                is_duplicate=base.is_duplicate,
                duplicate_of=base.duplicate_of,
                strategy=STRATEGY_HEURISTIC_FALLBACK,
                rationale=base.rationale,
                candidate_ids=base.candidate_ids,
            )
        }

    # --- LLM -------------------------------------------------------------------

    def _invoke_llm(
        self, title: str, raw_text: str, candidates: List[SimilarIncidentMatch]
    ) -> "_LLMVerdict":
        from pydantic import BaseModel, Field

        class _StructuredVerdict(BaseModel):
            duplicate_of: List[str] = Field(
                default_factory=list,
                description="IDs de los candidatos que son el MISMO incidente raíz.",
            )
            rationale: str = Field(
                default="",
                description="Justificación breve de la decisión.",
            )

        llm = self._llm_factory()
        structured = llm.with_structured_output(_StructuredVerdict)
        prompt = self._build_prompt(title, raw_text, candidates)
        raw_verdict = structured.invoke(prompt)
        return _LLMVerdict(
            duplicate_of=list(raw_verdict.duplicate_of),
            rationale=raw_verdict.rationale or "",
        )

    @staticmethod
    def _build_prompt(
        title: str, raw_text: str, candidates: List[SimilarIncidentMatch]
    ) -> str:
        lines = [
            "Eres un analista de incidentes. Decide qué candidatos describen el "
            "MISMO problema raíz que el incidente nuevo (no basta con compartir "
            "componente o síntoma superficial).",
            "",
            f"INCIDENTE NUEVO:\nTítulo: {title}\nDetalle: {raw_text}",
            "",
            "CANDIDATOS:",
        ]
        for c in candidates:
            lines.append(
                f"- {c.incident_id} (sim={c.similarity_score:.2f}, "
                f"componente={c.component}): {c.title} | {c.snippet}"
            )
        lines.append(
            "\nDevuelve solo los IDs que sean verdaderos duplicados en 'duplicate_of'."
        )
        return "\n".join(lines)

    # --- Puerto ----------------------------------------------------------------

    def detect_open_duplicates(
        self,
        incident_id: str,
        title: str,
        raw_text: str,
        duplicate_group_key: str,
    ) -> DuplicateDetectionResult:
        """Ejecuta el grafo y devuelve el veredicto de duplicados del incidente."""
        final_state: _DedupState = self._graph.invoke(
            {
                "incident_id": incident_id,
                "title": title,
                "raw_text": raw_text,
                "duplicate_group_key": duplicate_group_key,
            }
        )
        return final_state["result"]


class _LLMVerdict:
    """Veredicto normalizado del LLM (desacoplado de Pydantic hacia los nodos)."""

    def __init__(self, duplicate_of: List[str], rationale: str) -> None:
        self.duplicate_of = duplicate_of
        self.rationale = rationale


# Verificación en tiempo de import de que ambos adaptadores cumplen el puerto.
_HEURISTIC_PORT: type[DuplicateDetectorPort] = HeuristicDuplicateDetector
_LANGGRAPH_PORT: type[DuplicateDetectorPort] = LangGraphDuplicateDetector
