# Tareas — Hito 004: Persistencia PostgreSQL, salud operativa y runtime en contenedores

**Input**: `specs/004-postgres-container-runtime/{plan.md,spec.md}`
**Prerequisites**: `plan.md`, `spec.md`, `checklists/requirements.md` (16/16 en verde)

Historias de usuario (desde `spec.md`):
- **US1 (P1)**: Verificar salud operativa por HTTP (`GET /health`) y CLI (`health`).
- **US2 (P1)**: Seleccionar motor SQLite/PostgreSQL vía `DATABASE_URL` con paridad funcional tras `IncidentRepositoryPort`.
- **US3 (P2)**: Empaquetar y orquestar dos contenedores (`api` + `db`) con Docker Compose.

## Phase 1: Setup

- [X] T001 Confirmar `.specify/feature.json` → `specs/004-postgres-container-runtime` y `psycopg[binary]` presente en `pyproject.toml` y `uv.lock` (`uv add` no requerido).

## Phase 2: Foundational (bloqueante para las historias)

- [X] T002 [P] Añadir bloqueo TID251 de `psycopg` en `src/domain/ruff.toml`, `src/application/ruff.toml` y `src/adapters/inbound/ruff.toml`.
- [X] T003 Implementar `IncidentService.check_health()` en `src/application/services.py` delegando en `IncidentRepositoryPort.check_health()` y devolviendo `False` ante repositorio ausente o error.

**Checkpoint**: fronteras Ruff actualizadas y caso de uso de salud listo; pueden iniciar las historias.

## Phase 3: US1 (P1) — Salud operativa (`GET /health` y CLI `health`)

**Goal**: Exponer verificación real de conectividad (`200`/`503` en HTTP y `0`/`1` en CLI) con paridad JSON.
**Independent Test**: Consultar `/health` y CLI `health` con almacenamiento conectado y con almacenamiento caído (`check_health() == False`), sin depender de PostgreSQL ni Docker.

- [X] T004 [P] [US1] Crear `HealthResponse` en `src/adapters/inbound/api/schemas.py`.
- [X] T005 [US1] Añadir ruta `GET /health` (`200` `{"status":"ok","database":"connected"}` / `503` `{"status":"error","database":"unavailable"}`) en `src/adapters/inbound/api/app.py`.
- [X] T006 [P] [US1] Añadir comando `health` (JSON equivalente en `stdout`, código `0`/`1`) en `src/adapters/inbound/cli.py`.
- [X] T007 [US1] Crear escenarios BDD 1–2 en `tests/test_spec_004_runtime_health.py`.

**Checkpoint**: US1 funciona y es verificable de forma independiente.

## Phase 4: US2 (P1) — Adaptador PostgreSQL y selección dual por `DATABASE_URL`

**Goal**: Soportar PostgreSQL tras `IncidentRepositoryPort` sin ORM y seleccionar el motor mediante `DATABASE_URL`.
**Independent Test**: Invocar `create_repository` con SQLite, PostgreSQL (`postgresql://` y `postgres://`), valor vacío y esquema inválido; validar cumplimiento del puerto, SQL parametrizado `%s`, `ON CONFLICT DO UPDATE`, índices y `check_health` con `connect_timeout=3`.

- [X] T008 [US2] Implementar `PostgresIncidentRepository` en `src/adapters/outbound/postgres_repository.py` (`psycopg` con `dict_row`, SQL parametrizado `%s` con ramas separadas para `component_filter`, `INSERT ... ON CONFLICT DO UPDATE`, timestamps ISO 8601 en `TEXT`, inicialización perezosa e idempotente de tablas e índices `idx_incidents_dup_key` e `idx_incidents_status_component`, `check_health` con `connect_timeout=3` capturando `psycopg.Error`).
- [X] T009 [US2] Actualizar `src/adapters/outbound/factory.py` con `create_repository` (manteniendo alias `build_repository`) para `sqlite:///`, `postgresql://`/`postgres://`, default vacío `sqlite:///:memory:` y `ValueError` en esquemas no soportados; usar `create_repository` en `src/adapters/inbound/api/app.py` y `src/adapters/inbound/cli.py`.
- [X] T010 [US2] Añadir escenario BDD 3 (selección dual por `DATABASE_URL`, cumplimiento de `IncidentRepositoryPort` y pruebas del adaptador PostgreSQL con doble de conexión) en `tests/test_spec_004_runtime_health.py`.

**Checkpoint**: US1 y US2 funcionan de forma independiente y con paridad de almacenamiento.

## Phase 5: US3 (P2) — Contenedores reproducibles (`api` + `db`)

**Goal**: Proveer empaquetado reproducible con `uv` y orquestación de dos contenedores (`api` + `db` `postgres:16-alpine`).
**Independent Test**: Validar `Dockerfile`, `.dockerignore` y `docker-compose.yml` (imagen `postgres:16-alpine`, volumen nombrado, credenciales parametrizables, `pg_isready`, `DATABASE_URL`, `depends_on: service_healthy`, healthcheck `/health`).

- [X] T011 [P] [US3] Crear `.dockerignore` en la raíz del repositorio excluyendo `.git/`, `.venv/`, `.venv-win/`, cachés, `*.db`, `.env*`, `docs/`, `specs/` y `tests/`.
- [X] T012 [P] [US3] Crear `Dockerfile` en la raíz del repositorio (`python:3.12-slim`, `uv sync --frozen --no-dev`, arranque con `uvicorn src.adapters.inbound.api.app:create_app --factory`).
- [X] T013 [US3] Crear `docker-compose.yml` en la raíz del repositorio (`db` `postgres:16-alpine` con volumen nombrado, variables `${POSTGRES_*:-incidentops}` y healthcheck `pg_isready`; `api` con `DATABASE_URL` hacia `db`, `depends_on: service_healthy` y healthcheck en `/health`).
- [X] T014 [US3] Añadir escenario BDD 4 (verificación declarativa de `Dockerfile`, `.dockerignore` y `docker-compose.yml`) en `tests/test_spec_004_runtime_health.py`.

**Checkpoint**: las tres historias son verificables de forma independiente.

## Phase 6: Polish & verificación

- [X] T015 Ejecutar `uv run ruff check src/`, `uv run pytest -v`, CLI `health` y validación de `docker compose -f docker-compose.yml config` (o registrar indisponibilidad de Docker en el entorno); corregir hallazgos sin salirse de la spec.

## Dependencias y orden

Setup (`T001`) → Foundational (`T002`, `T003`) → US1 (`T004` → `T005`; `T006`; `T007`) → US2 (`T008` → `T009` → `T010`) → US3 (`T011`/`T012` → `T013` → `T014`) → Polish (`T015`).

## Ejecución en paralelo

- `T002` y `T003` tocan archivos distintos.
- Dentro de US1: `T004` (`schemas.py`) y `T006` (`cli.py`) son paralelizables tras `T003`.
- Dentro de US3: `T011` (`.dockerignore`) y `T012` (`Dockerfile`) son paralelizables.

## Alcance MVP

US1 + US2 entregan la salud operativa y la persistencia dual tras el puerto; US3 completa el runtime reproducible en dos contenedores exigido por H004.
