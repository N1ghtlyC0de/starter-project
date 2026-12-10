"""Pruebas OFFLINE de la suite de evaluación de triaje (Semana 4, ADR-006).

Sin red, Docker ni servidor MLflow: validan el golden dataset de 10 casos, los tres
scorers deterministas, la construcción offline del juez y el renderizador puro.
"""

import json
from pathlib import Path

from evals.inspect_eval import render_experiment_markdown
from evals.scorers.triage_scorers import (
    build_triage_rationale_judge,
    domain_contract_and_strategy,
    severity_exact_match,
    team_exact_match,
)

_REPO_ROOT = Path(__file__).resolve().parent.parent
_TRIAGE_GOLDEN = _REPO_ROOT / "evals" / "datasets" / "triage_golden.json"

VALID_SEVERITIES = {"P0", "P1", "P2", "P3"}
VALID_TEAMS = {"Backend-Core", "Platform-SRE", "Data-DBA", "Security-IAM"}


# --- Golden dataset ----------------------------------------------------------


def test_triage_golden_has_ten_valid_cases_with_full_coverage():
    cases = json.loads(_TRIAGE_GOLDEN.read_text(encoding="utf-8"))
    assert len(cases) == 10
    ids = [c["case_id"] for c in cases]
    assert len(set(ids)) == 10
    severities = {c["expectations"]["severity"] for c in cases}
    assert severities == VALID_SEVERITIES  # cobertura completa P0–P3
    for case in cases:
        assert case["expectations"]["recommended_team"] in VALID_TEAMS
        assert case["expectations"]["severity"] in VALID_SEVERITIES


# --- Scorers deterministas ---------------------------------------------------


def test_severity_and_team_exact_match_positive_negative():
    sev_ok = severity_exact_match(
        outputs={"severity": "P0"}, expectations={"severity": "P0"}
    )
    assert sev_ok.value == "yes"
    sev_bad = severity_exact_match(
        outputs={"severity": "P2"}, expectations={"severity": "P0"}
    )
    assert sev_bad.value == "no"

    team_bad = team_exact_match(
        outputs={"recommended_team": "Backend-Core"},
        expectations={"recommended_team": "Security-IAM"},
    )
    assert team_bad.value == "no"


def test_domain_contract_detects_fallback_and_bad_literals():
    good = domain_contract_and_strategy(
        outputs={
            "severity": "P0",
            "recommended_team": "Backend-Core",
            "strategy": "langgraph_agent",
        },
        expectations={"expected_agent_strategy": "langgraph_agent"},
    )
    assert good.value == "yes"

    degraded = domain_contract_and_strategy(
        outputs={
            "severity": "P0",
            "recommended_team": "Backend-Core",
            "strategy": "heuristic_fallback",
        },
        expectations={"expected_agent_strategy": "langgraph_agent"},
    )
    assert degraded.value == "no"

    bad_literal = domain_contract_and_strategy(
        outputs={
            "severity": "P9",
            "recommended_team": "Backend-Core",
            "strategy": "langgraph_agent",
        },
        expectations={"expected_agent_strategy": "langgraph_agent"},
    )
    assert bad_literal.value == "no"


# --- LLM-as-a-Judge (construcción offline) -----------------------------------


def test_build_triage_rationale_judge_offline():
    judge = build_triage_rationale_judge(judge_model="gemini-2.5-flash")
    assert judge.model == "gemini:/gemini-2.5-flash"
    assert judge.name == "triage_rationale_quality"


# --- Renderizador puro -------------------------------------------------------


def test_render_experiment_markdown_formats_table_and_cases():
    runs = [
        {
            "run_name": "triage_rules_baseline",
            "metrics": {"severity_exact_match/mean": 0.6},
            "cases": [
                {
                    "incident_id": "TRIAGE-01",
                    "outputs": {"severity": "P0"},
                    "expectations": {"severity": "P0"},
                    "feedbacks": [
                        {
                            "name": "severity_exact_match",
                            "value": "yes",
                            "rationale": "ok",
                        }
                    ],
                }
            ],
        },
        {
            "run_name": "triage_langgraph_agent",
            "metrics": {"severity_exact_match/mean": 0.9},
            "cases": [],
        },
    ]
    md = render_experiment_markdown("incidentops-triage-evals", runs)
    assert "# Reporte de experimento: incidentops-triage-evals" in md
    assert "triage_rules_baseline" in md
    assert "triage_langgraph_agent" in md
    assert "severity_exact_match/mean" in md
    assert "TRIAGE-01" in md
