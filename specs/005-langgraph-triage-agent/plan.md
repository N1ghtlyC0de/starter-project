# Plan de Implementación — Hito 005: Triaje agéntico con respaldo determinista

**Branch**: `feat/005-triage-agent` | **Date**: 2026-12-10 | **Spec**: [spec.md](spec.md)

**Input**: `specs/005-langgraph-triage-agent/spec.md` (5 escenarios BDD; contrato
`TriageClassifierPort`, agente LangGraph con fallback determinista, campos
`strategy`/`similar_incident_ids`, paridad REST/CLI/MCP) y `docs/adr/005-agente-triaje-langgraph-con-fallback.md`.

## Summary

Introducir `TriageClassifierPort` en la capa de aplicación y convertir el motor
determinista (`classify_incident_report`) en línea base y fallback vía
`RuleBasedTriageClassifier`. Implementar `LangGraphTriageAgent` en
`src/adapters/outbound/` (grafo de estados con recuperación semántica,
razonamiento con `ChatGoogleGenerativeAI` de salida estructurada y fallback
determinista por aristas condicionales). Inyectar el clasificador en
`IncidentService` (triaje y registro) y propagar `strategy`/`similar_incident_ids`
por REST, CLI y MCP. Verificar fronteras Ruff y pruebas 100 % offline.

## Technical Context

- **Language/Version**: Python >= 3.10, gestionado con `uv` (runtime local
  `.venv-win`, Python 3.15).
- **Primary Dependencies**: `langgraph`, `langchain-google-genai` (ya en
  `pyproject.toml`/`uv.lock`), FastAPI + Pydantic v2, Typer, `mcp[cli]`; `pytest`,
  `httpx`, `ruff` (dev). Sin `uv add` adicional.
- **Storage**: sin cambios de persistencia; se reutiliza `IncidentSemanticSearchPort`
  (ADR-004) como contexto del agente.
- **Testing**: `pytest` BDD con almacén semántico en memoria y LLM falso
  determinista; sin red, Docker ni Gemini real (FR-008).
- **Target Platform**: servicio web + CLI + MCP sobre arquitectura hexagonal
  (ADR-003/ADR-005).
- **Constraints**: `src/domain/` puro; LangGraph/LangChain/cliente LLM confinados
  a `src/adapters/outbound/`; `Optional[...]` en lugar de `X | None`; contratos
  públicos de triaje/SLA intactos; `TriageResult` conserva defaults; `uv run ruff
  check src/` y `uv run pytest -v` en verde.

## Constitution Check

- **I. Núcleo Determinista Único**: `classify_incident_report` permanece puro y
  determinista; pasa a ser línea base y fallback detrás del puerto (ADR-005). ✓
- **II. Arquitectura Hexagonal (ADR-003)**: `TriageClassifierPort` en aplicación;
  `LangGraphTriageAgent` y `RuleBasedTriageClassifier` en outbound;
  `IncidentService` depende solo del puerto; inbound cablea vía `factory`. ✓
- **III. Gobernanza Técnica y Calidad**: alineado con ADR-005 y Constitución
  v1.2.0; fronteras Ruff ya prohíben LangGraph/LangChain/MCP en dominio y
  aplicación; verificación con `ruff` y `pytest`. ✓

**Gates** (error si se violan): LangGraph/LangChain/cliente LLM prohibidos fuera
de `src/adapters/outbound/`; sin imports hacia afuera ni relativos a padres
(TID251/TID252); paridad REST/CLI/MCP; fallback determinista garantizado; pruebas
100 % offline; `uv run ruff check src/` y `uv run pytest -v` en verde.

## Project Structure

Documentación de esta feature: `spec.md`, `plan.md`, `tasks.md`. No se generan
`research.md`, `data-model.md`, `contracts/` ni `quickstart.md`: las decisiones
estructurales viven en ADR-005 y las clarificaciones en `spec.md`.

```text
src/domain/models.py                               # TriageResult += strategy, similar_incident_ids (con defaults)
src/application/ports.py                           # TriageClassifierPort (Protocol runtime_checkable)
src/application/services.py                        # IncidentService inyecta TriageClassifierPort; triaje y registro
src/adapters/outbound/langgraph_triage_agent.py    # RuleBasedTriageClassifier + LangGraphTriageAgent
src/adapters/outbound/factory.py                   # create_incident_service cablea agente/fallback según GEMINI_API_KEY
src/adapters/inbound/api/schemas.py                # TriageResponse + IncidentCreatedResponse (nuevos campos)
src/adapters/inbound/api/app.py                    # propaga strategy/similar_incident_ids
src/adapters/inbound/cli.py                        # propaga strategy/similar_incident_ids
src/adapters/inbound/mcp_server.py                 # triage_incident + create_incident (campos + docstrings)
tests/test_spec_005_triage_agent.py                # 5 escenarios BDD 100% offline + paridad MCP
```

**Structure Decision**: se mantiene la arquitectura hexagonal; el clasificador
con IA se agrega solo en `src/adapters/outbound/`, el puerto en `src/application/`
y el dominio solo gana dos campos con defaults.

## Fases

1. **Gobernanza** (hecha antes del código): `docs/ROADMAP.md` (Hito 005), ADR-005
   (MADR) y Constitución v1.2.0.
2. **Dominio y puerto**: `TriageResult` += `strategy`/`similar_incident_ids`;
   `TriageClassifierPort` en `ports.py`.
3. **Aplicación**: `IncidentService` inyecta el clasificador y lo usa en triaje y
   registro, con delegación al motor determinista cuando es `None`.
4. **Adaptadores outbound**: `RuleBasedTriageClassifier` y `LangGraphTriageAgent`;
   cableado en `factory.create_incident_service()`.
5. **Adaptadores inbound**: REST, CLI y MCP exponen los nuevos campos y
   documentan los dos tools MCP.
6. **Verificación**: `uv run ruff check src/`, `uv run pytest -v` (Semana 2 +
   guiadas Semana 3 + 005) y pruebas BDD 100 % offline.

## Complexity Tracking

Sin violaciones de la Constitución ni de ADR-003/ADR-005: no se requiere
justificación adicional.
