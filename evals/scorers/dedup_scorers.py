"""Scorers de deduplicación para MLflow 3 (ADR-006, Práctica Guiada Semana 4).

Dos scorers deterministas (`@scorer`) y un LLM-as-a-Judge (`make_judge`) sobre el
campo `rationale`. Solo `evals/` conoce MLflow; `src/` permanece desacoplado.

Nota de reconciliación: el `LangGraphDuplicateDetector` real emite
`strategy="semantic_llm"` cuando el LLM verifica candidatos. El golden dataset etiqueta
ese caso como `"langgraph_semantic_agent"`; `short_circuit_strategy` hace el mapeo.
"""

import os
from typing import Literal

from mlflow.entities import Feedback
from mlflow.genai import scorer
from mlflow.genai.judges import make_judge

DEFAULT_JUDGE_MODEL = "gemini-2.5-flash"

# Estrategias reales del detector (src/adapters/outbound/langgraph_duplicate_detector.py).
_STRATEGY_SEMANTIC_LLM = "semantic_llm"
_STRATEGY_SHORT_CIRCUIT = "semantic_short_circuit"
_STRATEGY_HEURISTIC_FALLBACK = "heuristic_fallback"
# Alias del golden dataset para "el agente decidió vía LLM".
_GOLDEN_AGENT_ALIAS = "langgraph_semantic_agent"


@scorer
def duplicate_decision_exact(outputs: dict, expectations: dict) -> Feedback:
    """Coincidencia exacta de la decisión de duplicado y del conjunto `duplicate_of`."""
    got_is_dup = bool(outputs.get("is_duplicate"))
    exp_is_dup = bool(expectations.get("is_duplicate"))
    got_of = set(outputs.get("duplicate_of") or [])
    exp_of = set(expectations.get("duplicate_of") or [])
    decision_ok = got_is_dup == exp_is_dup
    set_ok = got_of == exp_of
    if decision_ok and set_ok:
        return Feedback(
            name="duplicate_decision_exact",
            value="yes",
            rationale=(
                f"Decisión y referencias coinciden (is_duplicate={got_is_dup}, "
                f"duplicate_of={sorted(got_of)})."
            ),
        )
    reasons = []
    if not decision_ok:
        reasons.append(
            f"is_duplicate obtenido={got_is_dup} esperado={exp_is_dup}"
        )
    if not set_ok:
        reasons.append(
            f"duplicate_of obtenido={sorted(got_of)} esperado={sorted(exp_of)}"
        )
    return Feedback(
        name="duplicate_decision_exact",
        value="no",
        rationale="; ".join(reasons),
    )


@scorer
def short_circuit_strategy(outputs: dict, expectations: dict) -> Feedback:
    """Valida la estrategia emitida sin requerir trazas adicionales.

    - `heuristic_fallback` => "no" (degradación silenciosa: el agente no operó).
    - esperado `semantic_short_circuit` => exige `semantic_short_circuit`.
    - en otro caso => exige que el agente haya decidido vía LLM (`semantic_llm`,
      alias del golden `langgraph_semantic_agent`).
    """
    strategy = str(outputs.get("strategy") or "")
    expected = str(expectations.get("expected_agent_strategy") or "")

    if strategy == _STRATEGY_HEURISTIC_FALLBACK:
        return Feedback(
            name="short_circuit_strategy",
            value="no",
            rationale=(
                "Degradación silenciosa a 'heuristic_fallback': el agente semántico "
                "no operó (posible fallo de store/LLM o ausencia de clave)."
            ),
        )

    if expected == _STRATEGY_SHORT_CIRCUIT:
        ok = strategy == _STRATEGY_SHORT_CIRCUIT
        return Feedback(
            name="short_circuit_strategy",
            value="yes" if ok else "no",
            rationale=(
                f"Se esperaba cortocircuito sin LLM; estrategia={strategy!r}."
            ),
        )

    # Esperado: el agente decidió consultando al LLM.
    ok = strategy in (_STRATEGY_SEMANTIC_LLM, _GOLDEN_AGENT_ALIAS)
    return Feedback(
        name="short_circuit_strategy",
        value="yes" if ok else "no",
        rationale=(
            f"Se esperaba verificación semántica por el agente; estrategia={strategy!r}."
        ),
    )


_JUDGE_INSTRUCTIONS = (
    "Eres un evaluador experto de justificaciones de detección de duplicados de "
    "incidentes. Dado el incidente entrante en {{ inputs }}, la salida del sistema "
    "en {{ outputs }} y la verdad de referencia en {{ expectations }}, evalúa si el "
    "campo rationale de {{ outputs }} es COHERENTE con la decisión tomada, cita "
    "síntomas reales presentes en {{ inputs }} sin inventar causas no mencionadas, y "
    "distingue correctamente un duplicado real de un falso positivo. Responde 'yes' "
    "si la justificación está fundamentada y sin alucinaciones; responde 'no' si "
    "contradice la decisión, inventa hechos o es vaga."
)


def build_dedup_rationale_judge(judge_model: str | None = None):
    """Construye el juez de groundedness del `rationale` de deduplicación (offline)."""
    model_name = (
        judge_model
        or os.environ.get("GEMINI_JUDGE_MODEL")
        or DEFAULT_JUDGE_MODEL
    )
    return make_judge(
        name="dedup_rationale_groundedness",
        instructions=_JUDGE_INSTRUCTIONS,
        model=f"gemini:/{model_name}",
        feedback_value_type=Literal["yes", "no"],
        generate_rationale_first=True,
    )
