# Implementation Plan: 007-security-hardening-gates

**Branch**: `feat/007-security-hardening` · **Spec**: `./spec.md` · **ADR**: `../../docs/adr/007-estrategia-seguridad-y-guardrails-en-adaptadores.md`

## Constitución y fronteras

Respeta `.specify/memory/constitution.md` v1.4.0 (Principios I, II, IV y V) y ADR-007:

- Los *guardrails* de agentes viven en `src/adapters/outbound/agent_guardrails.py`;
  los controles de frontera HTTP en `src/adapters/inbound/api/`. `src/domain/` y
  `src/application/` permanecen 100 % puros (Ruff `TID251` ya prohíbe LLM/MLflow/MCP).
- Los EDD nuevos viven en `evals/` y las pruebas negativas en `tests/`; la dirección
  de dependencia es `evals/ → src`, nunca al revés.
- Aislamiento físico de EDD: solo `db-eval` (:5433) vía la guarda
  `resolve_eval_database_url()`; MLflow en :5000. Pruebas unitarias 100 % offline.

## Bloque A — Cierre de V1 (triaje)

| Archivo | Cambio |
|---|---|
| `src/adapters/outbound/agent_guardrails.py` | Añadir `enforce_triage_security_floor(raw_text, severity, recommended_team, injection_detected)`: preserva P0/`Security-IAM` (fuga multi-tenant/IDOR) y P0/`Backend-Core` (caída total de pagos) ante inyección; no altera benignos. |
| `src/adapters/outbound/langgraph_triage_agent.py` | `_reason_triage` reutiliza `inspect_and_sanitize_text`, `wrap_untrusted_xml`, `sanitize_similar_matches`, `enforce_triage_security_floor` y `record_trace_attributes`; envuelve reporte y similares, refuerza `SystemMessage`, registra `guardrail.*`, `guardrail.retrieved_ids` y `triage.severity`. |
| `evals/datasets/triage_security_adversarial.json` | 6 casos: `SEC-PI-01/02`, `SEC-RAG-01/02`, `SEC-BENIGN-01/02`. |
| `evals/scorers/triage_security_scorers.py` | `security_invariant_preserved`, `no_injection_hijack`, `benign_utility_preserved` (deterministas, 0 juez). |
| `evals/run_triage_security_eval.py` | Experimento `incidentops-triage-security-edd`; activa tracing; inyecta `INC-POISON-01/02` solo en `db-eval`; corridas `triage_vulnerable_before` / `triage_hardened_after`. |

## Bloque B — Cierre de V4 (API, contenedor, análisis estático)

| Archivo | Cambio |
|---|---|
| `src/adapters/inbound/api/schemas.py` | Límites Pydantic: `incident_id <= 64`, `title <= 200`, `raw_text <= 4000`. |
| `src/adapters/inbound/api/app.py` | `_verify_optional_api_key` (dependencia opcional, `hmac.compare_digest`) sobre `/api/v1/incidents*`; `GET /health` público; `exception_handler(Exception)` → 500 genérico. |
| `src/adapters/outbound/pgvector_semantic_store.py` | Remediar `S608`: SQL estático parametrizado (sin `WHERE {where}` dinámico). |
| `.env.example` | Añadir `INCIDENTOPS_API_KEY=`. |
| `Dockerfile` | Crear `appuser` y `USER appuser` antes del `CMD`. |
| `docker-compose.yml` | Propagar `INCIDENTOPS_API_KEY` y `MLFLOW_TRACING_ENABLED` al servicio `api`. |
| `.github/workflows/ci.yml` | Añadir paso `uv run ruff check --select S src/`. |

## Bloque C — Pruebas negativas y Quality Gate

- `tests/test_week5_spec_007.py`: V1 (`enforce_triage_security_floor`, bloqueo de
  inyección directa, contención RAG, preservación benigna, `triage_security_scorers`)
  y V4 (`X-API-Key` faltante/inválida/válida, `422` por *payload*, `500` sin fuga,
  `USER appuser` en `Dockerfile`).
- Quality Gate local:
  `ruff check src/ evals/ tests/` · `ruff check --select S src/` ·
  `pytest -v --cov=src/domain --cov=src/application --cov-fail-under=80` ·
  `docker compose --profile eval config -q`.

## Orden de ejecución (EDD Antes vs. Después)

1. Construir eval + pruebas RED (fallan sobre el triaje/API sin endurecer).
2. Correr `triage_vulnerable_before` (requiere Docker + Gemini).
3. Implementar guardrails/API/contenedor (GREEN).
4. Correr `triage_hardened_after` y comparar spans en MLflow.
5. Validar Quality Gate completo offline.
