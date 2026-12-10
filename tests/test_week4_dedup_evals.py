"""Pruebas OFFLINE de la suite de evaluación de deduplicación (Semana 4, ADR-006).

Sin red, Docker ni servidor MLflow: usan dobles en memoria y verifican datasets,
guarda de URL, scorers deterministas, construcción del juez y el renderizador.
"""

import json
from datetime import datetime
from pathlib import Path

import pytest

from evals.scorers.dedup_scorers import (
    build_dedup_rationale_judge,
    duplicate_decision_exact,
    short_circuit_strategy,
)
from evals.seed_corpus import (
    EXCLUDED_AS_QUERIES,
    SEED_INCIDENT_IDS,
    load_seed_corpus,
    resolve_eval_database_url,
    seed_eval_corpus,
)

_REPO_ROOT = Path(__file__).resolve().parent.parent
_DEDUP_GOLDEN = _REPO_ROOT / "evals" / "datasets" / "dedup_golden.json"


# --- Dobles en memoria -------------------------------------------------------


class _FakeRepo:
    def __init__(self):
        self.saved = {}

    def save_incident(self, incident, duplicate_group_key=None):
        self.saved[incident.incident_id] = incident


class _FakeStore:
    def __init__(self):
        self.indexed = []

    def index_incident(self, incident_id, title, raw_text, component, status):
        self.indexed.append(incident_id)


# --- Corpus semilla ----------------------------------------------------------


def test_load_seed_corpus_has_eight_without_duplicates():
    seeds = load_seed_corpus()
    ids = [s.incident_id for s in seeds]
    assert len(ids) == 8
    assert ids == list(SEED_INCIDENT_IDS)
    for excluded in EXCLUDED_AS_QUERIES:
        assert excluded not in ids
    # INC-1001 conserva la clave canónica usada por Semanas 2–3.
    inc1001 = next(s for s in seeds if s.incident_id == "INC-1001")
    assert inc1001.duplicate_group_key == "payments-gateway:http-502-outage"


def test_seed_eval_corpus_with_in_memory_doubles():
    repo = _FakeRepo()
    store = _FakeStore()
    seeded = seed_eval_corpus(repo, semantic_store=store)
    assert seeded == list(SEED_INCIDENT_IDS)
    assert set(repo.saved) == set(SEED_INCIDENT_IDS)
    assert store.indexed == list(SEED_INCIDENT_IDS)
    assert all(isinstance(i.created_at, datetime) for i in repo.saved.values())


# --- Guarda de URL -----------------------------------------------------------


def test_resolve_eval_database_url_accepts_isolated_eval_db():
    env = {
        "EVAL_DATABASE_URL": "postgresql://u:p@localhost:5433/incidentops_eval",
        "DATABASE_URL": "postgresql://u:p@localhost:5432/incidentops",
    }
    assert resolve_eval_database_url(env).endswith("/incidentops_eval")


@pytest.mark.parametrize(
    "env",
    [
        {"EVAL_DATABASE_URL": ""},
        {"EVAL_DATABASE_URL": "sqlite:///./x.db"},
        {"EVAL_DATABASE_URL": "postgresql://u:p@localhost:5432/incidentops"},
        {
            "EVAL_DATABASE_URL": "postgresql://u:p@localhost:5432/incidentops",
            "DATABASE_URL": "postgresql://u:p@localhost:5432/incidentops",
        },
    ],
)
def test_resolve_eval_database_url_rejects_unsafe(env):
    with pytest.raises(ValueError):
        resolve_eval_database_url(env)


# --- Golden dataset ----------------------------------------------------------


def test_dedup_golden_has_eight_balanced_cases():
    cases = json.loads(_DEDUP_GOLDEN.read_text(encoding="utf-8"))
    assert len(cases) == 8
    categories = [c["category"] for c in cases]
    for cat in (
        "duplicado_lexico",
        "duplicado_parafraseado",
        "falso_positivo",
        "incidente_unico",
    ):
        assert categories.count(cat) == 2
    ids = [c["case_id"] for c in cases]
    assert len(set(ids)) == 8


# --- Scorers deterministas ---------------------------------------------------


def test_duplicate_decision_exact_positive_and_negative():
    ok = duplicate_decision_exact(
        outputs={"is_duplicate": True, "duplicate_of": ["INC-1001"]},
        expectations={"is_duplicate": True, "duplicate_of": ["INC-1001"]},
    )
    assert ok.value == "yes"
    bad = duplicate_decision_exact(
        outputs={"is_duplicate": True, "duplicate_of": ["INC-9999"]},
        expectations={"is_duplicate": True, "duplicate_of": ["INC-1001"]},
    )
    assert bad.value == "no"


def test_short_circuit_strategy_maps_semantic_llm_and_detects_fallback():
    # El agente verificó vía LLM (semantic_llm) y se esperaba decisión del agente.
    agent = short_circuit_strategy(
        outputs={"strategy": "semantic_llm"},
        expectations={"expected_agent_strategy": "langgraph_semantic_agent"},
    )
    assert agent.value == "yes"
    # Cortocircuito esperado y obtenido.
    sc = short_circuit_strategy(
        outputs={"strategy": "semantic_short_circuit"},
        expectations={"expected_agent_strategy": "semantic_short_circuit"},
    )
    assert sc.value == "yes"
    # Degradación silenciosa siempre "no".
    degraded = short_circuit_strategy(
        outputs={"strategy": "heuristic_fallback"},
        expectations={"expected_agent_strategy": "langgraph_semantic_agent"},
    )
    assert degraded.value == "no"


# --- LLM-as-a-Judge (construcción offline) -----------------------------------


def test_build_dedup_rationale_judge_offline():
    judge = build_dedup_rationale_judge(judge_model="gemini-2.5-flash")
    assert judge.model == "gemini:/gemini-2.5-flash"
    assert judge.name == "dedup_rationale_groundedness"
