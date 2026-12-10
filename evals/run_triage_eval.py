"""Runner de evaluación de triaje en MLflow 3 (ADR-006, Taller Autónomo Semana 4).

Ejecuta dos corridas nombradas sobre el entorno aislado `db-eval`:
`triage_rules_baseline` (RuleBasedTriageClassifier) y `triage_langgraph_agent`
(LangGraphTriageAgent conectado a PgVectorIncidentSemanticStore). No modifica ningún
archivo dentro de `src/`.

Uso:
    uv run --env-file .env python -m evals.run_triage_eval [--skip-judge]
"""

import argparse
import json
import os
from pathlib import Path
from typing import Any, List

import mlflow

from evals.scorers.triage_scorers import (
    build_triage_rationale_judge,
    domain_contract_and_strategy,
    severity_exact_match,
    team_exact_match,
)
from evals.seed_corpus import (
    prepare_eval_environment,
    resolve_eval_database_url,
)
from src.adapters.outbound.langgraph_triage_agent import (
    LangGraphTriageAgent,
    RuleBasedTriageClassifier,
)
from src.adapters.outbound.pgvector_semantic_store import (
    PgVectorIncidentSemanticStore,
)

_DATASET_PATH = Path(__file__).resolve().parent / "datasets" / "triage_golden.json"
EXPERIMENT_NAME = "incidentops-triage-evals"
DEFAULT_TRACKING_URI = "http://localhost:5000"
BASELINE_STRATEGY = "heuristic_baseline"


def load_triage_dataset() -> List[dict]:
    """Devuelve `[{"inputs": ..., "expectations": ...}, ...]`."""
    cases = json.loads(_DATASET_PATH.read_text(encoding="utf-8"))
    return [
        {"inputs": case["inputs"], "expectations": case["expectations"]}
        for case in cases
    ]


def _classifier_predict_fn(classifier: Any):
    """Envuelve un clasificador como `predict_fn` (MLflow desempaqueta **inputs)."""

    def predict_fn(incident_id: str, raw_text: str) -> dict:
        result = classifier.classify(incident_id=incident_id, raw_text=raw_text)
        return {
            "incident_id": result.incident_id,
            "severity": result.severity,
            "component": result.component,
            "recommended_team": result.recommended_team,
            "duplicate_group_key": result.duplicate_group_key,
            "strategy": result.strategy,
            "similar_incident_ids": list(result.similar_incident_ids),
            "rationale": result.rationale,
        }

    return predict_fn


def main() -> int:
    parser = argparse.ArgumentParser(description="Eval de triaje en MLflow 3.")
    parser.add_argument(
        "--skip-judge",
        action="store_true",
        help="Ejecuta solo scorers deterministas (sin LLM-as-a-Judge).",
    )
    args = parser.parse_args()

    eval_dsn = resolve_eval_database_url()
    tracking_uri = os.environ.get("MLFLOW_TRACKING_URI") or DEFAULT_TRACKING_URI
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(EXPERIMENT_NAME)

    seeded = prepare_eval_environment()
    print(f"Corpus sembrado en db-eval: {len(seeded)} incidentes.")

    dataset = load_triage_dataset()
    scorers: List[Any] = [
        severity_exact_match,
        team_exact_match,
        domain_contract_and_strategy,
    ]
    if not args.skip_judge:
        scorers.append(build_triage_rationale_judge())

    semantic_store = PgVectorIncidentSemanticStore(dsn=eval_dsn)
    runs = {
        "triage_rules_baseline": RuleBasedTriageClassifier(
            strategy=BASELINE_STRATEGY
        ),
        "triage_langgraph_agent": LangGraphTriageAgent(
            semantic_store=semantic_store
        ),
    }

    results = {}
    for run_name, classifier in runs.items():
        with mlflow.start_run(run_name=run_name):
            mlflow.log_params({"classifier": type(classifier).__name__})
            result = mlflow.genai.evaluate(
                data=dataset,
                predict_fn=_classifier_predict_fn(classifier),
                scorers=scorers,
            )
            results[run_name] = getattr(result, "metrics", {})
            print(f"\n== {run_name} ==")
            for key, value in sorted(results[run_name].items()):
                print(f"  {key}: {value}")

    print("\nResumen comparativo (métricas /mean):")
    for run_name, metrics in results.items():
        means = {k: v for k, v in metrics.items() if k.endswith("/mean")}
        print(f"  {run_name}: {means}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
