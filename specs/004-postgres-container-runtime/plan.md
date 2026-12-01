# Plan de Implementación — Hito 004: Persistencia PostgreSQL, salud operativa y runtime en contenedores

**Branch**: `004-postgres-container-runtime` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: `specs/004-postgres-container-runtime/spec.md` (RNF + 4 escenarios BDD; contrato `GET /health`, CLI `health`, selección por `DATABASE_URL`, orquestación `api` + `db`; clarificaciones Q1–Q3 confirmadas)

## Summary

Incorporar el adaptador outbound `PostgresIncidentRepository` con `psycopg[binary]` (sin ORM) detrás de `IncidentRepositoryPort`, habilitar la selección dual SQLite/PostgreSQL en `factory.create_repository` vía `DATABASE_URL`, exponer `GET /health` (`200`/`503`) y CLI `health` (`0`/`1`), reforzar las fronteras Ruff contra `psycopg` fuera de `outbound`, y empaquetar el runtime reproducible en dos contenedores (`api` + `db` `postgres:16-alpine`).

## Technical Context

- **Language/Version**: Python >= 3.10 (3.12 en runtime y contenedor), gestionado con `uv`.
- **Primary Dependencies**: `psycopg[binary]` (ya instalado en `pyproject.toml` / `uv.lock`), FastAPI + Pydantic v2, Typer, uvicorn, `sqlite3` (stdlib); `pytest`, `httpx`, `ruff` (dev). Sin `uv add` adicional.
- **Storage**: dual tras `IncidentRepositoryPort`: SQLite por defecto (`sqlite:///:memory:`) y PostgreSQL (`postgresql://` / `postgres://`), timestamps ISO 8601 en `TEXT`, SQL parametrizado (`%s`) con consulta diferenciada para `component_filter` (evitando `IndeterminateDatatype` en PostgreSQL), `INSERT ... ON CONFLICT DO UPDATE`, índices `idx_incidents_dup_key (duplicate_group_key, status)` e `idx_incidents_status_component (status, component)`, inicialización perezosa e idempotente del esquema (`_ensure_schema`) para no bloquear `/health` si la BD está caída, y `connect_timeout=3`.
- **Testing**: `pytest` BDD (`Given/When/Then`), `TestClient`, `CliRunner` y dobles/mocks de `psycopg` sin requerir servidor PostgreSQL activo (RNF-005).
- **Target Platform**: Linux local / Docker (`python:3.12-slim` + `postgres:16-alpine`).
- **Project Type**: servicio web + CLI sobre arquitectura hexagonal (ADR-003/ADR-004).
- **Constraints**: `src/domain/` intacto y puro; `psycopg` confinado a `src/adapters/outbound/`; sin ORMs; usar `Optional[...]` (sin `X | None`); `uv run ruff check src/` y `uv run pytest -v` en verde.

## Constitution Check

- **I. Núcleo Determinista Único**: cero cambios en `src/domain/`; las reglas de triaje, SLA y vocabularios permanecen intactos. ✓
- **II. Arquitectura Hexagonal (ADR-003)**: `PostgresIncidentRepository` implementa `IncidentRepositoryPort`; `IncidentService.check_health()` orquesta sin conocer drivers; `GET /health` y CLI `health` delegan en `IncidentService` y obtienen el repositorio vía `factory.create_repository()`. ✓
- **III. Gobernanza Técnica y Calidad**: alineado con ADR-004 y Constitución v1.1.0 (`psycopg[binary]` como driver, no ORM); se añade bloqueo de `psycopg` en `src/{domain,application,adapters/inbound}/ruff.toml`; verificación con `ruff`, `pytest` y validación de Compose. ✓

**Gates** (error si se violan): `psycopg` prohibido fuera de `src/adapters/outbound/`; sin imports hacia afuera ni relativos a padres (TID251/TID252); paridad REST/CLI en `health`; sin interpolación SQL; `uv run ruff check src/` y `uv run pytest -v` en verde.

## Project Structure

Documentación de esta feature: `spec.md`, `plan.md`, `tasks.md`, `checklists/requirements.md`. No se generan `research.md`, `data-model.md`, `contracts/` ni `quickstart.md` para evitar verbosidad redundante: todas las decisiones estructurales viven en ADR-004 y las clarificaciones en `spec.md`.

```text
src/adapters/outbound/postgres_repository.py  # PostgresIncidentRepository (psycopg dict_row, %s, ON CONFLICT, índices, check_health)
src/adapters/outbound/factory.py              # create_repository (y alias build_repository) con selección SQLite/PostgreSQL
src/application/services.py                   # IncidentService.check_health()
src/adapters/inbound/api/schemas.py           # HealthResponse
src/adapters/inbound/api/app.py               # GET /health (200 / 503) usando create_repository
src/adapters/inbound/cli.py                   # subcomando health (JSON + códigos 0 / 1) usando create_repository
src/domain/ruff.toml                          # añadir bloqueo TID251 de psycopg
src/application/ruff.toml                     # añadir bloqueo TID251 de psycopg
src/adapters/inbound/ruff.toml                # añadir bloqueo TID251 de psycopg
Dockerfile                                    # python:3.12-slim + uv sync --frozen --no-dev + uvicorn --factory
.dockerignore                                 # exclusión de .git, .venv, cachés, *.db, .env*, docs/tests/specs
docker-compose.yml                            # db (postgres:16-alpine, volumen, pg_isready) + api (DATABASE_URL, depends_on, /health)
tests/test_spec_004_runtime_health.py         # 4 escenarios BDD + verificación de puerto, SQL parametrizado y Compose
```

**Structure Decision**: se mantiene la arquitectura hexagonal existente; el nuevo adaptador PostgreSQL se agrega únicamente en `src/adapters/outbound/` y el empaquetado de contenedores vive en la raíz del repositorio.

## Fases

1. **Setup y fronteras**: confirmar `psycopg[binary]` y añadir `psycopg` a los `ruff.toml` de dominio, aplicación e inbound.
2. **US1 — Salud operativa (`GET /health` + CLI `health`)**: `IncidentService.check_health()`, `HealthResponse`, ruta `/health` (`200`/`503`), comando CLI `health` (`0`/`1`) y escenarios BDD 1–2.
3. **US2 — Adaptador PostgreSQL y fábrica dual**: `PostgresIncidentRepository` cumpliendo `IncidentRepositoryPort`, `factory.create_repository` (con normalización `postgres://` y default `sqlite:///:memory:`), y escenario BDD 3.
4. **US3 — Contenedores reproducibles**: `Dockerfile`, `.dockerignore`, `docker-compose.yml` y escenario BDD 4.
5. **Verificación final**: `uv run ruff check src/`, `uv run pytest -v`, CLI `health` y validación de `docker-compose.yml`.

## Complexity Tracking

Sin violaciones de la Constitución ni de ADR-003/ADR-004: no se requiere justificación adicional.
