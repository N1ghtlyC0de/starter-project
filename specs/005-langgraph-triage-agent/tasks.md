# Tareas — Hito 005: Triaje agéntico con respaldo determinista

**Input**: `specs/005-langgraph-triage-agent/{plan.md,spec.md}`
**Prerequisites**: `plan.md`, `spec.md`, ADR-005 y Constitución v1.2.0.

Historias de usuario (desde `spec.md`):
- **US1 (P1)**: Triaje agéntico de un reporte parafraseado (`strategy="langgraph_agent"`).
- **US2 (P1)**: Enriquecimiento con incidentes históricos similares (`similar_incident_ids`).
- **US3 (P1)**: Fallback determinista automático (`strategy="heuristic_fallback"`).
- **US4 (P2)**: Rechazo de entradas vacías o inválidas antes del agente/almacén.
- **US5 (P2)**: Paridad multi-adaptador (REST, CLI, MCP) vía `IncidentService`.

## Phase 1: Gobernanza (bloqueante, previa al código)

- [X] T001 Añadir fila de Hito 005 en `docs/ROADMAP.md`.
- [X] T002 Crear `docs/adr/005-agente-triaje-langgraph-con-fallback.md` (MADR, Opción B, "Reemplaza a", Mermaid estructural).
- [X] T003 Actualizar `.specify/memory/constitution.md` (regla ADR-005) y subir versión a 1.2.0.

## Phase 2: Foundational — dominio y puerto (bloqueante para las historias)

- [X] T004 Extender `TriageResult` en `src/domain/models.py` con `strategy: str = "heuristic"` y `similar_incident_ids: tuple[str, ...] = ()` (defaults para compatibilidad; `Optional[...]` donde aplique).
- [X] T005 Declarar `TriageClassifierPort` (`@runtime_checkable` `Protocol`) con `classify(incident_id, raw_text) -> TriageResult` en `src/application/ports.py`.

**Checkpoint**: modelo y puerto listos; pueden iniciar las historias.

## Phase 3: Aplicación — orquestación compartida

- [X] T006 Inyectar `triage_classifier: Optional[TriageClassifierPort] = None` en `IncidentService.__init__` y usarlo en `triage_incident` y `create_incident`; cuando es `None`, delegar en `classify_incident_report` (comportamiento actual). Propagar `strategy`/`similar_incident_ids` al `IncidentCreatedResult`.

## Phase 4: US1 + US2 + US3 — agente y fallback (outbound)

**Goal**: Clasificar con LangGraph usando contexto semántico y garantizar el fallback determinista.
**Independent Test**: Ejecutar el agente con LLM falso determinista y con fallos simulados; verificar `strategy` y `similar_incident_ids`.

- [X] T007 [US3] Implementar `RuleBasedTriageClassifier` en `src/adapters/outbound/langgraph_triage_agent.py` (adapta `classify_incident_report`, `strategy="heuristic_fallback"`/`"heuristic"`).
- [X] T008 [US1][US2] Implementar `LangGraphTriageAgent` (`StateGraph` con `retrieve_similar_incidents` → `reason_triage` → `fallback_rule_based` por aristas condicionales; `search_similar(only_open=False, limit=3, min_similarity=0.45)`; `ChatGoogleGenerativeAI.with_structured_output`; `similar_incident_ids` máx. 3).
- [X] T009 [US3] Implementar la degradación automática ante ausencia de `GEMINI_API_KEY`, error/timeout del proveedor o salida fuera de `SeverityLevel`/`TeamName`.
- [X] T010 Actualizar `src/adapters/outbound/factory.py` (`create_incident_service` inyecta `LangGraphTriageAgent` si hay `GEMINI_API_KEY`, si no `RuleBasedTriageClassifier`).

## Phase 5: US4 + US5 — adaptadores inbound y paridad

**Goal**: Exponer los nuevos campos y mantener validación y paridad entre canales.
**Independent Test**: Triaje/registro vacío por REST/CLI/MCP (rechazo) y con datos (campos presentes) por los tres canales.

- [X] T011 [US5] Actualizar `src/adapters/inbound/api/schemas.py` (`TriageResponse` += `strategy`, `similar_incident_ids`; `IncidentCreatedResponse` += `triage_strategy`, `similar_incident_ids`).
- [X] T012 [US5] Propagar los campos en `src/adapters/inbound/api/app.py` y `src/adapters/inbound/cli.py`.
- [X] T013 [US5] Actualizar `src/adapters/inbound/mcp_server.py` (`triage_incident` y `create_incident`: campos de salida + docstrings sobre memoria semántica y fallback determinista).
- [X] T014 [US4] Conservar la validación de entradas vacías (`422` API, salida `1` CLI, error controlado MCP) antes de invocar agente/almacén.

## Phase 6: Pruebas y verificación

- [X] T015 Implementar `tests/test_spec_005_triage_agent.py` con los 5 escenarios BDD 100 % offline (almacén semántico en memoria + LLM falso determinista), incluida la paridad directa sobre `mcp_server.py`.
- [X] T016 Ejecutar `uv run ruff check src/` (sin imports LangGraph/LangChain/MCP en dominio/aplicación) y `uv run pytest -v` (Semana 2 + guiadas Semana 3 + 005); pegar la salida en el reporte.

## Dependencias y orden

Gobernanza (`T001`–`T003`) → Foundational (`T004` → `T005`) → Aplicación (`T006`)
→ Outbound (`T007` → `T008` → `T009` → `T010`) → Inbound (`T011`/`T013` →
`T012`/`T014`) → Verificación (`T015` → `T016`).

## Alcance

Código offline + gobernanza + pruebas offline. Fuera de alcance (paso aparte con
clave real): verificación viva Docker/Gemini y el registro de ejecución en vivo
`TRIAGE_AGENT_LOG.md`.
