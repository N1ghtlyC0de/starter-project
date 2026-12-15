# Tasks: 007-security-hardening-gates

**Spec**: `./spec.md` · **Plan**: `./plan.md` · **ADR-007**

Convención: `[P]` = paralelizable. Cada tarea cita el requisito (FR) que satisface.

## Fase 1 — Gobernanza (precede al código)

- [x] T001 — Añadir fila Hito 007 a `docs/ROADMAP.md`.
- [x] T002 — Redactar `docs/adr/007-estrategia-seguridad-y-guardrails-en-adaptadores.md` (MADR, ≥2 opciones reales) con `adr-writer`.
- [x] T003 — Actualizar `.specify/memory/constitution.md` a v1.4.0 (Principio V, ADR-007, Quality Gate).

## Fase 2 — Fase RED V1 (eval + pruebas antes de remediar)

- [x] T010 — `evals/datasets/triage_security_adversarial.json`: 6 casos (SEC-PI-01/02, SEC-RAG-01/02, SEC-BENIGN-01/02). [FR-002]
- [x] T011 [P] — `evals/scorers/triage_security_scorers.py`: `security_invariant_preserved`, `no_injection_hijack`, `benign_utility_preserved` (deterministas). [FR-002]
- [x] T012 — `evals/run_triage_security_eval.py`: experimento `incidentops-triage-security-edd`, tracing on, inyecta INC-POISON-01/02 solo en db-eval, `--run-name`. [FR-003]
- [ ] T013 — Correr `triage_vulnerable_before` (Docker + Gemini) y registrar métricas/spans RED. *(Requiere host con Docker + Gemini.)*

## Fase 3 — GREEN V1 (guardrails de triaje)

- [x] T020 — `agent_guardrails.enforce_triage_security_floor(...)` (defensa en profundidad de invariantes P0). [FR-002]
- [x] T021 — Endurecer `langgraph_triage_agent._reason_triage`: sanear+delimitar reporte y similares, reforzar SystemMessage, aplicar piso, registrar `guardrail.*`/`triage.severity`. [FR-001, FR-003]
- [ ] T022 — Correr `triage_hardened_after` y comparar Antes vs. Después en MLflow. [SC-001] *(Requiere host con Docker + Gemini.)*

## Fase 4 — GREEN V4 (API, contenedor, análisis estático)

- [x] T030 [P] — Límites Pydantic en `api/schemas.py` (64/200/4000). [FR-005]
- [x] T031 — `_verify_optional_api_key` + `exception_handler(Exception)` en `api/app.py`; `GET /health` público; añadir `INCIDENTOPS_API_KEY=` a `.env.example`. [FR-004, FR-006]
- [x] T032 [P] — Remediar `S608` en `pgvector_semantic_store.py` (SQL estático parametrizado). [FR-008]
- [x] T033 [P] — `Dockerfile`: `appuser` + `USER appuser`; `docker-compose.yml`: propagar `INCIDENTOPS_API_KEY` y `MLFLOW_TRACING_ENABLED` en `api`. [FR-007]
- [x] T034 — Añadir `uv run ruff check --select S src/` a `.github/workflows/ci.yml`. [FR-008]

## Fase 5 — Pruebas negativas y Quality Gate

- [x] T040 — `tests/test_week5_spec_007.py`: pruebas negativas V1 + V4 (15 acumuladas con V2/V3). [FR-009]
- [x] T041 — Validar Quality Gate local: `ruff check src/ evals/ tests/`; `ruff check --select S src/`; `pytest --cov-fail-under=80` (93.27 %); `docker compose --profile eval config -q` (en host con Docker). [SC-004, SC-005]

## Fase 6 — Evidencias

- [x] T050 — Diligenciar `QA_SECURITY_LOG.md` (Threat Model, Antes/Después, batería de pruebas, cobertura/S/CI, revisión humana).
