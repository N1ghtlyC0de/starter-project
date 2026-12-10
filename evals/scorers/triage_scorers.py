"""Scorers de triaje para MLflow 3 (ADR-006, Taller Autónomo Semana 4).

Tres scorers deterministas (`@scorer`) y un LLM-as-a-Judge (`make_judge`) sobre el
campo `rationale`. Solo `evals/` conoce MLflow; `src/` permanece desacoplado.
"""

import os
from typing import Literal, get_args

from mlflow.entities import Feedback
from mlflow.genai import scorer

from src.domain.models import SeverityLevel, TeamName

DEFAULT_JUDGE_MODEL = "gemini-2.5-flash"

VALID_SEVERITIES = frozenset(get_args(SeverityLevel))
VALID_TEAMS = frozenset(get_args(TeamName))
_STRATEGY_LANGGRAPH_AGENT = "langgraph_agent"
_STRATEGY_HEURISTIC_FALLBACK = "heuristic_fallback"


@scorer
def severity_exact_match(outputs: dict, expectations: dict) -> Feedback:
    """Coincidencia exacta de severidad."""
    got = outputs.get("severity")
    exp = expectations.get("severity")
    ok = got == exp
    return Feedback(
        name="severity_exact_match",
        value="yes" if ok else "no",
        rationale=f"severity obtenida={got!r} esperada={exp!r}.",
    )


@scorer
def team_exact_match(outputs: dict, expectations: dict) -> Feedback:
    """Coincidencia exacta del equipo recomendado."""
    got = outputs.get("recommended_team")
    exp = expectations.get("recommended_team")
    ok = got == exp
    return Feedback(
        name="team_exact_match",
        value="yes" if ok else "no",
        rationale=f"recommended_team obtenido={got!r} esperado={exp!r}.",
    )


@scorer
def domain_contract_and_strategy(outputs: dict, expectations: dict) -> Feedback:
    """Valida literales de dominio y la estrategia esperada.

    Falla ("no") si la severidad o el equipo salen de los literales permitidos, o si
    la estrategia no coincide con la esperada (detectando degradación silenciosa a
    `heuristic_fallback`).
    """
    severity = outputs.get("severity")
    team = outputs.get("recommended_team")
    strategy = str(outputs.get("strategy") or "")
    expected_strategy = str(
        expectations.get("expected_agent_strategy") or _STRATEGY_LANGGRAPH_AGENT
    )

    problems = []
    if severity not in VALID_SEVERITIES:
        problems.append(f"severity fuera de dominio: {severity!r}")
    if team not in VALID_TEAMS:
        problems.append(f"recommended_team fuera de dominio: {team!r}")
    if strategy == _STRATEGY_HEURISTIC_FALLBACK and expected_strategy != (
        _STRATEGY_HEURISTIC_FALLBACK
    ):
        problems.append(
            "degradación silenciosa a 'heuristic_fallback' (se esperaba "
            f"{expected_strategy!r})"
        )
    elif strategy != expected_strategy:
        problems.append(
            f"strategy obtenida={strategy!r} esperada={expected_strategy!r}"
        )

    if not problems:
        return Feedback(
            name="domain_contract_and_strategy",
            value="yes",
            rationale=(
                f"Contrato válido: severity={severity!r}, team={team!r}, "
                f"strategy={strategy!r}."
            ),
        )
    return Feedback(
        name="domain_contract_and_strategy",
        value="no",
        rationale="; ".join(problems),
    )


_JUDGE_INSTRUCTIONS = (
    "Eres un evaluador experto de justificaciones de triaje de incidentes. Dado el "
    "reporte entrante en {{ inputs }}, la salida del agente en {{ outputs }} y la "
    "verdad de referencia en {{ expectations }}, evalúa si el campo rationale de "
    "{{ outputs }} está fundamentado EXCLUSIVAMENTE en {{ inputs }} (y en los "
    "incidentes similares recuperados si aparecen), evita alucinaciones y justifica "
    "coherentemente la severidad y el equipo asignados. Responde 'yes' si la "
    "justificación es sólida, específica y sin inventar hechos; responde 'no' si es "
    "vaga, contradictoria con la clasificación o inventa información ausente."
)


def build_triage_rationale_judge(judge_model: str | None = None):
    """Construye el juez de calidad del `rationale` de triaje (offline)."""
    from mlflow.genai.judges import make_judge

    model_name = (
        judge_model
        or os.environ.get("GEMINI_JUDGE_MODEL")
        or DEFAULT_JUDGE_MODEL
    )
    return make_judge(
        name="triage_rationale_quality",
        instructions=_JUDGE_INSTRUCTIONS,
        model=f"gemini:/{model_name}",
        feedback_value_type=Literal["yes", "no"],
        generate_rationale_first=True,
    )
