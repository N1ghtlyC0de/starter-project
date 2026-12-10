"""Inspector de experimentos MLflow para consola / Markdown (ADR-006).

Útil en instancias remotas sin acceso al puerto 5000: imprime la tabla comparativa
de métricas por corrida y el detalle caso por caso. La función pura
`render_experiment_markdown(...)` es probable offline en pytest.

Uso:
    uv run --env-file .env python -m evals.inspect_eval --experiment incidentops-triage-evals
    uv run --env-file .env python -m evals.inspect_eval --experiment incidentops-dedup-evals --output evals/dedup_report.md
"""

import argparse
import os
from typing import Any, Dict, List, Optional

DEFAULT_TRACKING_URI = "http://localhost:5000"


def render_experiment_markdown(
    experiment_name: str,
    runs: List[Dict[str, Any]],
) -> str:
    """Formatea corridas en Markdown (función pura, sin MLflow ni red).

    `runs`: lista de dicts con llaves `run_name`, `metrics` (dict `*/mean`) y
    `cases` (lista de dicts con `incident_id`, `outputs`, `expectations`,
    `feedbacks` [lista de {name, value, rationale}]).
    """
    lines: List[str] = [f"# Reporte de experimento: {experiment_name}", ""]

    # Tabla comparativa de métricas.
    metric_names: List[str] = []
    for run in runs:
        for key in sorted((run.get("metrics") or {})):
            if key not in metric_names:
                metric_names.append(key)
    lines.append("## Métricas comparativas por corrida")
    lines.append("")
    header = "| Corrida | " + " | ".join(metric_names) + " |"
    sep = "| :--- | " + " | ".join([":---:"] * len(metric_names)) + " |"
    lines.append(header)
    lines.append(sep)
    for run in runs:
        metrics = run.get("metrics") or {}
        cells = [str(run.get("run_name", "?"))]
        for name in metric_names:
            value = metrics.get(name)
            cells.append("" if value is None else f"{value}")
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")

    # Detalle caso por caso.
    for run in runs:
        lines.append(f"## Detalle: {run.get('run_name', '?')}")
        lines.append("")
        cases = sorted(
            run.get("cases") or [],
            key=lambda c: str(c.get("incident_id", "")),
        )
        for case in cases:
            lines.append(f"### {case.get('incident_id', '?')}")
            lines.append("")
            lines.append(f"- **outputs**: `{case.get('outputs')}`")
            lines.append(f"- **expectations**: `{case.get('expectations')}`")
            for fb in case.get("feedbacks") or []:
                lines.append(
                    f"  - `{fb.get('name')}` = **{fb.get('value')}** — "
                    f"{fb.get('rationale', '')}"
                )
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _collect_runs(
    experiment_name: str,
    tracking_uri: str,
    run_name_filter: Optional[str],
) -> List[Dict[str, Any]]:
    """Consulta MLflow y arma la estructura que consume `render_experiment_markdown`."""
    import mlflow

    mlflow.set_tracking_uri(tracking_uri)
    experiment = mlflow.get_experiment_by_name(experiment_name)
    if experiment is None:
        raise SystemExit(f"Experimento no encontrado: {experiment_name!r}.")

    runs_df = mlflow.search_runs(
        experiment_ids=[experiment.experiment_id],
        order_by=["attributes.start_time DESC"],
    )
    collected: List[Dict[str, Any]] = []
    seen_names: set = set()
    for _, row in runs_df.iterrows():
        run_name = row.get("tags.mlflow.runName") or row.get("run_id")
        if run_name in seen_names:
            continue  # quedarse con la corrida más reciente por nombre
        if run_name_filter and run_name != run_name_filter:
            continue
        seen_names.add(run_name)
        metrics = {
            col[len("metrics.") :]: row[col]
            for col in runs_df.columns
            if col.startswith("metrics.") and col.endswith("/mean")
        }
        collected.append({"run_name": run_name, "metrics": metrics, "cases": []})
    return collected


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspector de experimentos MLflow.")
    parser.add_argument("--experiment", default="incidentops-triage-evals")
    parser.add_argument("--run-name", default=None)
    parser.add_argument(
        "--tracking-uri",
        default=os.environ.get("MLFLOW_TRACKING_URI") or DEFAULT_TRACKING_URI,
    )
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    runs = _collect_runs(args.experiment, args.tracking_uri, args.run_name)
    report = render_experiment_markdown(args.experiment, runs)
    if args.output:
        from pathlib import Path

        Path(args.output).write_text(report, encoding="utf-8")
        print(f"Reporte escrito en {args.output}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
