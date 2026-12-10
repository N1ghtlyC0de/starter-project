# Implementation Plan: 006-triage-agent-evals

**Branch**: `006-triage-agent-evals` · **Spec**: `./spec.md` · **ADR**: `../../docs/adr/006-plataforma-evaluacion-agentes-mlflow.md`

## Constitución y fronteras

Respeta `.specify/memory/constitution.md` v1.3.0 (Principio IV) y ADR-006:

- Todo el código nuevo vive en `evals/` y `tests/`; **cero** cambios en `src/`.
- Dirección de dependencia: `evals/ → src.adapters.outbound.factory` y modelos de
  dominio; nunca al revés.
- `mlflow` prohibido por Ruff (`TID251`) en `src/domain/`, `src/application/`,
  `src/adapters/inbound/` (ya endurecido en los `ruff.toml` por capa).
- Aislamiento físico: solo `db-eval` (:5433); guarda dura en
  `resolve_eval_database_url()`.

## Infraestructura (Práctica Guiada, Bloque 1)

- `pyproject.toml`: dependencia `mlflow>=3.14.0` (API `mlflow.genai`).
- `.env.example`: `EVAL_DATABASE_URL`, `GEMINI_JUDGE_MODEL`, `MLFLOW_TRACKING_URI`.
- `docker-compose.yml`: servicios `db-eval` y `mlflow` bajo `profiles: ["eval"]`,
  volúmenes `postgres_eval_data` y `mlflow_data`.

## Módulos de evaluación

| Archivo | Rol |
|---|---|
| `evals/__init__.py` | Paquete. |
| `evals/seed_corpus.py` | Guarda de URL, reset de tablas, siembra de los 8 incidentes canónicos en `db-eval`, `prepare_eval_environment()`, `main()`. |
| `evals/datasets/dedup_golden.json` | 8 casos de deduplicación (Práctica Guiada). |
| `evals/datasets/triage_golden.json` | 10 casos de triaje (Taller Autónomo). |
| `evals/scorers/__init__.py` | Paquete de scorers. |
| `evals/scorers/dedup_scorers.py` | `duplicate_decision_exact`, `short_circuit_strategy`, `build_dedup_rationale_judge`. |
| `evals/scorers/triage_scorers.py` | `severity_exact_match`, `team_exact_match`, `domain_contract_and_strategy`, `build_triage_rationale_judge`. |
| `evals/run_dedup_eval.py` | Runner dedup: 2 corridas + `--skip-judge`. |
| `evals/run_triage_eval.py` | Runner triaje: 2 corridas + `--skip-judge`. |
| `evals/inspect_eval.py` | Inspector CLI/Markdown con `render_experiment_markdown()` puro. |

## Reconciliación de contratos con el código de Semana 3

- Detector de duplicados emite `strategy="semantic_llm"` cuando el LLM verifica; el
  golden lo etiqueta `"langgraph_semantic_agent"`. El scorer `short_circuit_strategy`
  mapea: `expected="langgraph_semantic_agent"` ⇒ acepta `semantic_llm`;
  `expected="semantic_short_circuit"` ⇒ exige `semantic_short_circuit`; cualquier
  `heuristic_fallback` ⇒ `"no"`.
- Triaje baseline usa `RuleBasedTriageClassifier(strategy="heuristic_baseline")`; el
  scorer `domain_contract_and_strategy` compara contra
  `expectations["expected_agent_strategy"] == "langgraph_agent"`.
- `predict_fn` recibe las llaves de `inputs` como `**inputs` (MLflow 3 desempaqueta).

## Pruebas (100 % offline)

`tests/test_week4_dedup_evals.py` y `tests/test_week4_triage_evals.py`: dobles en
memoria para repositorio, store y LLM; sin red, Docker ni MLflow server. Cubren
guarda de URL, validez de ambos golden datasets, scorers positivos/negativos,
construcción offline de ambos jueces y `render_experiment_markdown()`.

## Verificación

```
uv run ruff check src/ evals/ tests/
uv run pytest -v
```
