# Tareas — Hito 003: Ciclo de vida, duplicados y SLA

**Input**: `specs/003-incident-lifecycle-sla/{plan.md,spec.md}`
**Prerequisites**: `plan.md`, `spec.md`, `checklists/requirements.md` (clarificaciones resueltas)

Historias de usuario (desde `spec.md`):
- **US1 (P1)**: Registrar incidentes con clasificación y detección de duplicados abiertos.
- **US2 (P1)**: Auditar el SLA de un incidente registrado en un instante de referencia.
- **US3 (P2)**: Registrar y auditar desde la CLI con paridad REST.

## Phase 1: Setup

- [X] T001 Confirmar `.specify/feature.json` → `specs/003-incident-lifecycle-sla`; sin dependencias nuevas (`uv add` no requerido).

## Phase 2: Foundational (bloqueante para las historias)

- [X] T002 Ampliar `src/domain/models.py`: `Incident` con `recommended_team` y `duplicate_group_key` (`Optional`), sin alterar contratos públicos.
- [X] T003 Añadir helper interno de normalización naive/aware en `src/domain/sla_calculator.py`; mantener intactas las firmas de `evaluate_sla_status`, `get_sla_rule_for_severity` y `classify_incident_report`.
- [X] T004 Actualizar `src/adapters/outbound/sqlite_repository.py`: columnas `recommended_team`/`duplicate_group_key`, índice `idx_incidents_dup_key (duplicate_group_key, status)` y mapeo fila → entidad.
- [X] T005 Añadir `IncidentNotFoundError` en `src/application/services.py` (error compartido por registro y auditoría).

**Checkpoint**: dominio, persistencia y errores listos; se pueden iniciar las historias.

## Phase 3: US1 (P1) — Registro de incidentes

**Goal**: Registrar un reporte y devolver 201 con clasificación, `is_duplicate` y `duplicate_of`.
**Independent Test**: Registrar un reporte nuevo (201, sin duplicado) y otro con clave compartida con un abierto y un resuelto (201, duplicado del abierto más antiguo); ID ya existente → 409.

- [X] T006 [US1] Implementar `create_incident` en `src/application/services.py`: validación vacía, ID `INC-<HEX8>`, `created_at` opcional, estado `OPEN`, 409 si el ID ya existe, duplicados vía `find_open_duplicates` (más antiguo, desempate por ID) y `duplicate_of=null` cuando no los hay.
- [X] T007 [P] [US1] Crear `CreateIncidentRequest` e `IncidentCreatedResponse` en `src/adapters/inbound/api/schemas.py`.
- [X] T008 [US1] Añadir `POST /api/v1/incidents` en `src/adapters/inbound/api/app.py` (422 / 409 / 201).
- [X] T009 [P] [US1] Crear escenarios BDD 1–2 en `tests/test_spec_003_lifecycle_sla.py`.

**Checkpoint**: US1 funciona de forma independiente.

## Phase 4: US2 (P1) — Auditoría de SLA

**Goal**: Consultar el SLA de un incidente en un instante de referencia explícito.
**Independent Test**: Caso P2 viernes 17:00 → lunes 09:00 = 120/480/360, sin banderas; ID inexistente → 404; referencia anterior → 422.

- [X] T010 [US2] Implementar `evaluate_incident_sla` en `src/application/services.py`: `get_incident`, normalización de marcas, `IncidentNotFoundError`, validación temporal y delegación en `evaluate_sla_status`.
- [X] T011 [P] [US2] Crear `SLAEvaluationResponse` en `src/adapters/inbound/api/schemas.py`.
- [X] T012 [US2] Añadir `GET /api/v1/incidents/{incident_id}/sla` en `src/adapters/inbound/api/app.py` (404 / 422 / 200).
- [X] T013 [P] [US2] Crear escenarios BDD 3–4 en `tests/test_spec_003_lifecycle_sla.py`.

**Checkpoint**: US1 y US2 funcionan de forma independiente.

## Phase 5: US3 (P2) — CLI `create` y `sla`

**Goal**: Misma registro y auditoría desde la terminal con salida JSON y códigos 0/1.
**Independent Test**: Ejecutar `create` y `sla` sobre el mismo estado y comparar con la API; campos vacíos → código 1.

- [X] T014 [US3] Añadir comandos `create` y `sla` en `src/adapters/inbound/cli.py` (JSON, códigos 0/1, delegación en `IncidentService`).
- [X] T015 [US3] Crear escenario BDD 5 de paridad en `tests/test_spec_003_lifecycle_sla.py`.

**Checkpoint**: las tres historias funcionan y son verificables de forma independiente.

## Phase 6: Polish & verificación

- [X] T016 Ejecutar `uv run ruff check src/`, `uv run pytest -v` y los comandos CLI de la fase; corregir hallazgos sin salirse de la spec.

## Dependencias y orden

Setup → Foundational (T002 → T003 → T004 → T005) → US1 (T006 → T007/T008; T009) → US2 (T010 → T011/T012; T013) → US3 (T014 → T015) → Polish.
T007/T009 y T011/T013 son paralelizables entre sí (archivos distintos); US2 depende de T005 y T003, no de US1.

## Ejecución en paralelo

- T002 y T005 tocan archivos distintos; T007 y T011 comparten `schemas.py` (secuenciales).
- Las pruebas de cada historia se escriben antes de su implementación y se verifican con `pytest`.

## Alcance MVP

US1 + US2 entregan el valor completo (registro y auditoría); US3 se incluye en el mismo hito por la paridad obligatoria de ADR-003.
