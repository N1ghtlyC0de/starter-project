# Tareas — Hito 002: Resumen de Incidentes Activos

Historias de usuario (desde `spec.md`):
- **US1 (P1)**: Consultar resumen de incidentes activos por API HTTP (`GET /api/v1/incidents/summary`).
- **US2 (P2)**: Consultar resumen por CLI (`summary [--component] [--reference-time]`).

## Phase 1: Setup

- [X] T001 Crear `specs/002-active-incidents-summary/plan.md` y `tasks.md` (este archivo)

## Phase 2: Foundational (bloqueantes previos a las historias)

- [X] T002 Crear `src/application/ports.py` con `IncidentRepositoryPort` (`save_incident`, `get_incident`, `find_open_duplicates`, `list_active_incidents`, `check_health`)
- [X] T003 Crear `src/adapters/outbound/factory.py` con `DATABASE_URL` default `sqlite:///:memory:` y `build_repository()`
- [X] T004 Migrar persistencia de `src/incident_repository.py` a `src/adapters/outbound/sqlite_repository.py` implementando `IncidentRepositoryPort`
- [X] T005 Añadir `get_active_incidents_summary(component_filter, reference_time)` a `src/application/services.py`, consumiendo `list_active_incidents` del `IncidentRepositoryPort` y aplicando `evaluate_sla_status` del dominio (`src/domain/sla_calculator.py`) para `elapsed_minutes`, `is_breached` y `requires_escalation`.
- [X] T006 Configurar `[tool.ruff.lint] select=["E4","E7","E9","F","TID"]` en `pyproject.toml`
- [X] T007 Crear `ruff.toml` jerárquicos en `src/domain/`, `src/application/`, `src/adapters/inbound/` (TID251 banned-api, TID252 ban-relative-imports="parents")

## Phase 3: US1 (P1) — API resumen activo

- [X] T008 [US1] Crear esquema `ActiveIncidentsSummaryResponse` en `src/adapters/inbound/api/schemas.py`
- [X] T009 [US1] Añadir ruta `GET /api/v1/incidents/summary` en `src/adapters/inbound/api/app.py` (`component` y `reference_time` opcionales; 200 con detalle vacío)
- [X] T010 [US1] Crear `tests/test_spec_002_summary.py` con 4 escenarios BDD (resumen global sin RESOLVED, filtro por componente, caso vacío, paridad CLI)

## Phase 4: US2 (P2) — CLI summary

- [X] T011 [P] [US2] Añadir comando `summary [--component] [--reference-time]` a `src/adapters/inbound/cli.py` (salida JSON, código de salida 0)
- [X] T012 [US2] Verificar paridad API/CLI en `tests/test_spec_002_summary.py`

## Phase 5: Polish & Cross-Cutting

- [X] T013 Ejecutar `uv run ruff check src/` (verde) y `uv run pytest -v` (verde)
- [X] T014 Actualizar `AGENTS.md` a la estructura hexagonal actual (puertos, outbound, CLI `summary`, config Ruff).

## Dependencias y orden

T002 → T003 → T004 → T005 (foundational, secuencial). T008/T009 (US1) dependen de T005. T010 depende de T008/T009. T011 (US2) depende de T005. T012 depende de T008/T009/T011. T014 final.

## Ejecución en paralelo

- T006 y T007 son independientes entre sí y de las tareas de código (solo config).
- T008 (esquema) y T009 (ruta) son secuenciales dentro de US1 pero independientes de T011 (CLI) una vez listo T005.

## Alcance MVP

Solo User Story 1 (API `GET /api/v1/incidents/summary`) + su prueba; US2 (CLI `summary`) se entrega en el mismo hito por paridad obligatoria (ADR-003).
