"""Adaptadores secundarios de clasificación de triaje (ADR-005).

- `RuleBasedTriageClassifier`: determinista, adapta `classify_incident_report` del
  dominio. Es la línea base y el fallback; no requiere red ni LLM.
- `LangGraphTriageAgent`: orquesta recuperación semántica + razonamiento con LLM
  mediante un `StateGraph` de LangGraph, con fallback automático y garantizado al
  motor determinista.

Solo este adaptador outbound conoce LangGraph y el cliente LLM; el dominio y la
aplicación permanecen desacoplados (ADR-003/ADR-005).
"""

import os
import sys
from typing import Any, Callable, List, Optional, Tuple, TypedDict, get_args

from langgraph.graph import END, StateGraph

from src.adapters.outbound.observability import configure_mlflow_tracing
from src.application.ports import (
    IncidentSemanticSearchPort,
    TriageClassifierPort,
)
from src.domain.models import (
    ComponentName,
    SeverityLevel,
    SimilarIncidentMatch,
    TeamName,
    TriageResult,
)
from src.domain.triage_rules import classify_incident_report

DEFAULT_CHAT_MODEL = "gemini-3.5-flash-lite"
RETRIEVAL_LIMIT = 3
RETRIEVAL_MIN_SIMILARITY = 0.45
MAX_SIMILAR_IDS = 3

STRATEGY_HEURISTIC = "heuristic"
STRATEGY_HEURISTIC_FALLBACK = "heuristic_fallback"
STRATEGY_LANGGRAPH_AGENT = "langgraph_agent"

VALID_SEVERITIES: Tuple[str, ...] = get_args(SeverityLevel)
VALID_TEAMS: Tuple[str, ...] = get_args(TeamName)
VALID_COMPONENTS: Tuple[str, ...] = get_args(ComponentName)


class RuleBasedTriageClassifier:
    """Clasificador determinista que adapta el motor de reglas del dominio."""

    def __init__(self, strategy: str = STRATEGY_HEURISTIC_FALLBACK) -> None:
        self._strategy = strategy

    def classify(self, incident_id: str, raw_text: str) -> TriageResult:
        """Clasifica con `classify_incident_report` y marca la estrategia usada."""
        base = classify_incident_report(incident_id, raw_text)
        return TriageResult(
            incident_id=base.incident_id,
            severity=base.severity,
            component=base.component,
            recommended_team=base.recommended_team,
            duplicate_group_key=base.duplicate_group_key,
            rationale=base.rationale,
            consistency_ratio=base.consistency_ratio,
            strategy=self._strategy,
            similar_incident_ids=(),
        )


class _TriageState(TypedDict, total=False):
    """Estado tipado que fluye por el grafo de clasificación de triaje."""

    incident_id: str
    raw_text: str
    similar: List[SimilarIncidentMatch]
    similar_incident_ids: Tuple[str, ...]
    result: TriageResult


def _default_llm_factory() -> Any:
    """Construye el cliente de chat de Google con salida estructurada."""
    from langchain_google_genai import ChatGoogleGenerativeAI

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        raise RuntimeError("El triaje con LLM requiere GEMINI_API_KEY.")
    model = os.environ.get("GEMINI_MODEL") or DEFAULT_CHAT_MODEL
    return ChatGoogleGenerativeAI(model=model, google_api_key=api_key, temperature=0)


class LangGraphTriageAgent:
    """Clasifica triaje combinando contexto semántico y razonamiento con LLM.

    Degrada de forma automática y silenciosa al `RuleBasedTriageClassifier` cuando
    falta `GEMINI_API_KEY`, el proveedor falla/expira, o el modelo produce una
    salida fuera de los literales válidos (`SeverityLevel`/`TeamName`).
    """

    def __init__(
        self,
        semantic_store: Optional[IncidentSemanticSearchPort] = None,
        llm_factory: Optional[Callable[[], Any]] = None,
    ) -> None:
        # Trazabilidad opt-in (no-op con MLFLOW_TRACING_ENABLED=false). Habilita
        # trazas detalladas incluso en evals que instancian el agente directamente.
        configure_mlflow_tracing()
        self._store = semantic_store
        self._fallback = RuleBasedTriageClassifier(
            strategy=STRATEGY_HEURISTIC_FALLBACK
        )
        self._llm_factory = llm_factory or _default_llm_factory
        self._graph = self._build_graph()

    def _build_graph(self) -> Any:
        graph = StateGraph(_TriageState)
        graph.add_node("retrieve_similar_incidents", self._retrieve_similar_incidents)
        graph.add_node("reason_triage", self._reason_triage)
        graph.add_node("fallback_rule_based", self._fallback_rule_based)
        graph.set_entry_point("retrieve_similar_incidents")
        graph.add_conditional_edges(
            "retrieve_similar_incidents",
            self._route_after_retrieval,
            {
                "reason_triage": "reason_triage",
                "fallback_rule_based": "fallback_rule_based",
            },
        )
        graph.add_edge("reason_triage", END)
        graph.add_edge("fallback_rule_based", END)
        return graph.compile()

    # --- Nodos -----------------------------------------------------------------

    def _retrieve_similar_incidents(self, state: _TriageState) -> _TriageState:
        """Recupera incidentes similares como contexto; nunca aborta la clasificación."""
        if self._store is None:
            return {"similar": [], "similar_incident_ids": ()}
        try:
            matches = self._store.search_similar(
                state["raw_text"],
                limit=RETRIEVAL_LIMIT,
                only_open=False,
                exclude_incident_id=state["incident_id"],
                min_similarity=RETRIEVAL_MIN_SIMILARITY,
            )
        except Exception as exc:  # noqa: BLE001 — el contexto es best-effort.
            print(
                f"[triage] fallo del almacén semántico: {exc!r}",
                file=sys.stderr,
            )
            return {"similar": [], "similar_incident_ids": ()}
        ids = tuple(m.incident_id for m in matches[:MAX_SIMILAR_IDS])
        return {"similar": matches, "similar_incident_ids": ids}

    def _route_after_retrieval(self, state: _TriageState) -> str:
        """Si no hay clave/cliente LLM utilizable, va directo al fallback."""
        try:
            self._llm_factory()
        except Exception as exc:  # noqa: BLE001 — clave ausente o cliente inválido.
            print(
                f"[triage] LLM no disponible, usando fallback: {exc!r}",
                file=sys.stderr,
            )
            return "fallback_rule_based"
        return "reason_triage"

    def _reason_triage(self, state: _TriageState) -> _TriageState:
        """Clasifica con el LLM de salida estructurada; degrada ante error/salida inválida."""
        try:
            verdict = self._invoke_llm(state["raw_text"], state.get("similar", []))
        except Exception as exc:  # noqa: BLE001 — timeout/clave/formato -> fallback.
            print(
                f"[triage] fallo de razonamiento LLM: {exc!r}",
                file=sys.stderr,
            )
            return self._fallback_rule_based(state)

        if (
            verdict.severity not in VALID_SEVERITIES
            or verdict.recommended_team not in VALID_TEAMS
            or verdict.component not in VALID_COMPONENTS
        ):
            print(
                "[triage] salida LLM fuera de los literales válidos; usando fallback.",
                file=sys.stderr,
            )
            return self._fallback_rule_based(state)

        similar_ids = state.get("similar_incident_ids", ())
        component: ComponentName = verdict.component  # type: ignore[assignment]
        severity: SeverityLevel = verdict.severity  # type: ignore[assignment]
        team: TeamName = verdict.recommended_team  # type: ignore[assignment]
        group_key = verdict.duplicate_group_key.strip() or f"{component}:agent-triage"
        return {
            "result": TriageResult(
                incident_id=state["incident_id"],
                severity=severity,
                component=component,
                recommended_team=team,
                duplicate_group_key=group_key,
                rationale=verdict.rationale or "Clasificación emitida por el agente.",
                consistency_ratio=1.0,
                strategy=STRATEGY_LANGGRAPH_AGENT,
                similar_incident_ids=similar_ids,
            )
        }

    def _fallback_rule_based(self, state: _TriageState) -> _TriageState:
        """Degradación determinista garantizada; conserva el contexto recuperado."""
        base = self._fallback.classify(state["incident_id"], state["raw_text"])
        return {
            "result": TriageResult(
                incident_id=base.incident_id,
                severity=base.severity,
                component=base.component,
                recommended_team=base.recommended_team,
                duplicate_group_key=base.duplicate_group_key,
                rationale=base.rationale,
                consistency_ratio=base.consistency_ratio,
                strategy=STRATEGY_HEURISTIC_FALLBACK,
                similar_incident_ids=state.get("similar_incident_ids", ()),
            )
        }

    # --- LLM -------------------------------------------------------------------

    def _invoke_llm(
        self, raw_text: str, similar: List[SimilarIncidentMatch]
    ) -> "_LLMTriage":
        from pydantic import BaseModel, Field

        class _StructuredTriage(BaseModel):
            severity: str = Field(description="Severidad P0, P1, P2 o P3.")
            component: str = Field(description="Componente afectado del vocabulario.")
            recommended_team: str = Field(description="Equipo responsable.")
            duplicate_group_key: str = Field(
                default="", description="Clave kebab-case <componente>:<categoría>."
            )
            rationale: str = Field(default="", description="Justificación breve.")

        llm = self._llm_factory()
        structured = llm.with_structured_output(_StructuredTriage)
        prompt = self._build_prompt(raw_text, similar)
        raw = structured.invoke(prompt)
        return _LLMTriage(
            severity=raw.severity,
            component=raw.component,
            recommended_team=raw.recommended_team,
            duplicate_group_key=raw.duplicate_group_key or "",
            rationale=raw.rationale or "",
        )

    @staticmethod
    def _build_prompt(
        raw_text: str, similar: List[SimilarIncidentMatch]
    ) -> str:
        lines = [
            "Eres un analista de triaje de incidentes. Clasifica el reporte por su "
            "impacto real, aunque falten palabras clave literales.",
            "",
            "SEVERIDAD VÁLIDA:",
            "- P0: indisponibilidad crítica o exposición activa de datos.",
            "- P1: degradación severa con riesgo inminente de caída.",
            "- P2: degradación acotada sin caída del servicio.",
            "- P3: mantenimiento, cosmético o sin impacto operativo.",
            "",
            f"COMPONENTES VÁLIDOS: {', '.join(VALID_COMPONENTS)}.",
            f"EQUIPOS VÁLIDOS: {', '.join(VALID_TEAMS)}.",
            "",
            f"REPORTE NUEVO:\n{raw_text}",
        ]
        if similar:
            lines.append("")
            lines.append("INCIDENTES SIMILARES (contexto de referencia):")
            for m in similar:
                lines.append(
                    f"- {m.incident_id} (sim={m.similarity_score:.2f}, "
                    f"componente={m.component}): {m.title} | {m.snippet}"
                )
        lines.append(
            "\nResponde solo con severidad, componente, equipo, clave de duplicados "
            "y una justificación breve, usando exclusivamente los literales válidos."
        )
        return "\n".join(lines)

    # --- Puerto ----------------------------------------------------------------

    def classify(self, incident_id: str, raw_text: str) -> TriageResult:
        """Ejecuta el grafo y devuelve el resultado de triaje del incidente."""
        final_state: _TriageState = self._graph.invoke(
            {"incident_id": incident_id, "raw_text": raw_text}
        )
        return final_state["result"]


class _LLMTriage:
    """Veredicto normalizado del LLM (desacoplado de Pydantic hacia los nodos)."""

    def __init__(
        self,
        severity: str,
        component: str,
        recommended_team: str,
        duplicate_group_key: str,
        rationale: str,
    ) -> None:
        self.severity = severity
        self.component = component
        self.recommended_team = recommended_team
        self.duplicate_group_key = duplicate_group_key
        self.rationale = rationale


# Verificación en tiempo de import de que ambos adaptadores cumplen el puerto.
_RULE_BASED_PORT: type[TriageClassifierPort] = RuleBasedTriageClassifier
_LANGGRAPH_PORT: type[TriageClassifierPort] = LangGraphTriageAgent
