"""Runner de evaluación de deduplicación en MLflow 3 (ADR-006).

Ejecuta dos corridas nombradas sobre el entorno aislado `db-eval`:
`dedup_heuristic_baseline` (HeuristicDuplicateDetector) y `dedup_langgraph_agent`
(LangGraphDuplicateDetector). No modifica ningún archivo dentro de `src/`.

Uso:
    uv run --env-file .env python -m evals.run_dedup_eval [--skip-judge]
"""

import argparse
import json
import os
from pathlib import Path
from typing import Any, List

import mlflow

from evals.scorers.dedup_scorers import (
    build_dedup_rationale_judge,
    duplicate_decision_exact,
    short_circuit_strategy,
)
from evals.seed_corpus import (
    prepare_eval_environment,
    resolve_eval_database_url,
)
from src.adapters.outbound.factory import create_repository
from src.adapters.outbound.langgraph_duplicate_detector import (
    HeuristicDuplicateDetector,
    LangGraphDuplicateDetector,
)
from src.adapters.outbound.pgvector_semantic_store import (
    PgVectorIncidentSemanticStore,
)

_DATASET_PATH = Path(__file__).resolve().parent / "datasets" / "dedup_golden.json"
EXPERIMENT_NAME = "incidentops-dedup-evals"
DEFAULT_TRACKING_URI = "http://localhost:5000"


def load_dedup_dataset() -> List[dict]:
    """Devuelve `[{"inputs": ..., "expectations": ...}, ...]`."""
    cases = json.loads(_DATASET_PATH.read_text(encoding="utf-8"))
    return [
        {"inputs": case["inputs"], "expectations": case["expectations"]}
        for case in cases
    ]


def _detector_predict_fn(detector: Any):
    """Envuelve un detector como `predict_fn` (MLflow desempaqueta inputs: **inputs)."""

    def predict_fn(
        incident_id: str,
        title: str,
        raw_text: str,
        duplicate_group_key: str,
    ) -> dict:
        result = detector.detect_open_duplicates(
            incident_id=incident_id,
            title=title,
            raw_text=raw_text,
            duplicate_group_key=duplicate_group_key,
        )
        return {
            "is_duplicate": result.is_duplicate,
            "duplicate_of": list(result.duplicate_of),
            "strategy": result.strategy,
            "rationale": result.rationale,
            "candidate_ids": list(result.candidate_ids),
        }

    return predict_fn


def main() -> int:
    parser = argparse.ArgumentParser(description="Eval de deduplicación en MLflow 3.")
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

    # Siembra aislada (sin tocar la base operativa `db`).
    seeded = prepare_eval_environment()
    print(f"Corpus sembrado en db-eval: {len(seeded)} incidentes.")

    dataset = load_dedup_dataset()
    scorers: List[Any] = [duplicate_decision_exact, short_circuit_strategy]
    if not args.skip_judge:
        scorers.append(build_dedup_rationale_judge())

    repository = create_repository(eval_dsn)
    semantic_store = PgVectorIncidentSemanticStore(dsn=eval_dsn)
    runs = {
        "dedup_heuristic_baseline": HeuristicDuplicateDetector(repository),
        "dedup_langgraph_agent": LangGraphDuplicateDetector(
            semantic_store=semantic_store, repo=repository
        ),
    }

    results = {}
    for run_name, detector in runs.items():
        with mlflow.start_run(run_name=run_name):
            mlflow.log_params({"detector": type(detector).__name__})
            result = mlflow.genai.evaluate(
                data=dataset,
                predict_fn=_detector_predict_fn(detector),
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
