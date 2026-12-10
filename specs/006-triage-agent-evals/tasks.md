# Tasks: 006-triage-agent-evals

Orden causal: Roadmap(006) → ADR-006 → Constitución → Spec Kit → implementación.

## Gobernanza (Reto 1)

- [x] T001 Añadir Hito 006 a `docs/ROADMAP.md`.
- [x] T002 Redactar `docs/adr/006-plataforma-evaluacion-agentes-mlflow.md` (MADR, 4 opciones, Mermaid estructural).
- [x] T003 Actualizar `.specify/memory/constitution.md` → v1.3.0 (Principio IV).

## Infraestructura (Práctica Guiada, Bloque 1)

- [x] T004 Añadir `mlflow>=3.14.0` a `pyproject.toml`.
- [x] T005 Añadir `EVAL_DATABASE_URL`, `GEMINI_JUDGE_MODEL`, `MLFLOW_TRACKING_URI` a `.env.example`.
- [x] T006 Bloquear `mlflow` (TID251) en los tres `ruff.toml` por capa.
- [x] T007 Añadir servicios `db-eval` + `mlflow` bajo `profiles: ["eval"]` y sus volúmenes en `docker-compose.yml`.

## Corpus semilla aislado (Bloque 1.2)

- [x] T008 `evals/__init__.py` y `evals/seed_corpus.py` con guarda de URL, reset, siembra de 8 incidentes, `prepare_eval_environment()` y `main()`.

## Suite de deduplicación (Bloque 2 — Práctica Guiada)

- [x] T009 `evals/datasets/dedup_golden.json` (8 casos, 4 categorías).
- [x] T010 `evals/scorers/dedup_scorers.py` (`duplicate_decision_exact`, `short_circuit_strategy`, `build_dedup_rationale_judge`).
- [x] T011 `evals/run_dedup_eval.py` (2 corridas, `--skip-judge`).
- [x] T012 `evals/inspect_eval.py` con `render_experiment_markdown()` puro.

## Suite de triaje (Reto 2 — Taller Autónomo)

- [x] T013 `evals/datasets/triage_golden.json` (10 casos, cobertura P0–P3).
- [x] T014 `evals/scorers/triage_scorers.py` (`severity_exact_match`, `team_exact_match`, `domain_contract_and_strategy`, `build_triage_rationale_judge`).
- [x] T015 `evals/run_triage_eval.py` (2 corridas, `--skip-judge`).

## Pruebas offline y verificación

- [x] T016 `tests/test_week4_dedup_evals.py` (100 % offline).
- [x] T017 `tests/test_week4_triage_evals.py` (100 % offline).
- [x] T018 `uv run ruff check src/ evals/ tests/` → `All checks passed!`.
- [x] T019 `uv run pytest -v` → 100 % PASSED (heredadas + Semana 4).

## Pendiente de ejecución en vivo (Reto 3 — requiere Docker + GEMINI_API_KEY)

- [ ] T020 Correr `run_dedup_eval` y `run_triage_eval` contra `db-eval` + MLflow y llenar `EVALS_LOG.md` (matriz Humano-vs-Juez). Requiere contenedores y cuota Gemini; se ejecuta en entorno con Docker.
