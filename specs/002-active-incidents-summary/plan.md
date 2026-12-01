# Plan de Implementación — Hito 002: Resumen de Incidentes Activos

**Feature**: `002-active-incidents-summary`
**Directorio**: `specs/002-active-incidents-summary/`
**Espec**: `spec.md` (4 escenarios BDD: resumen global sin RESOLVED, filtro por componente, caso vacío, paridad CLI; contrato `GET /api/v1/incidents/summary` con `component` opcional, CLI `summary [--component] [--reference-time]`; vacío → 200 con `total_active=0`, `breached_count=0`, `incidents=[]`; `reference_time` opcional)

## 1. Contexto Técnico

- **Stack**: Python >=3.10, stdlib `sqlite3`, FastAPI, Pydantic v2, Typer, pytest, ruff; gestor `uv`.
- **Arquitectura**: Hexagonal (ADR-003). Dependencias siempre hacia adentro: `adapters → application → domain`.
- **`src/domain/`**: núcleo puro, solo stdlib. Sin cambios (modelos, triaje, SLA ya existen; reglas de SLA/triaje no se tocan).
- **`src/application/`**: `IncidentRepositoryPort` (`typing.Protocol`) con `save_incident`, `get_incident`, `find_open_duplicates`, `list_active_incidents`, `check_health`; `IncidentService.get_active_incidents_summary(component_filter, reference_time)`.
- **`src/adapters/outbound/`**: `sqlite_repository.py` + `factory.py`; `DATABASE_URL` con default `sqlite:///:memory:`; migra persistencia heredada de `src/incident_repository.py`.
- **`src/adapters/inbound/api/`**: esquema `ActiveIncidentsSummaryResponse`; ruta `GET /api/v1/incidents/summary` (`component` y `reference_time` opcionales; 200 con detalle vacío cuando no hay coincidencia).
- **`src/adapters/inbound/cli.py`**: comando `summary [--component] [--reference-time]`, salida JSON, código de salida 0.
- **Calidad**: `pyproject.toml` con `[tool.ruff.lint] select=["E4","E7","E9","F","TID"]`; `ruff.toml` jerárquicos en `src/domain/`, `src/application/` y `src/adapters/inbound/` (TID251 banned-api, TID252 ban-relative-imports="parents").
- **Pruebas**: `tests/test_spec_002_summary.py` (BDD Given/When/Then; paridad API/CLI; casos vacío y filtro inexistente).
- **Validación vacía**: vive solo en `IncidentService` (API → 422, CLI → 1); no se duplica en adaptadores.

## 2. Constitución Check (`.specify/memory/constitution.md`)

- **I. Núcleo Determinista Único**: reglas de negocio en `src/domain/`; el resumen de activos es consulta de solo lectura a través del puerto, sin duplicar reglas fuera del dominio. ✓
- **II. Arquitectura Hexagonal (ADR-003)**: puerto `IncidentRepositoryPort` en aplicación; adaptador outbound SQLite implementa el puerto; inbound no conoce `sqlite3` ni repositorios concretos. ✓
- **III. Gobernanza Técnica**: `uv run ruff check src/` para fronteras hexagonales; `uv run pytest -v` para BDD. La decisión de persistencia ya tiene ADR-001/003; no requiere ADR nuevo. ✓

## 3. Gates (error si se violan)

- `src/domain/` no importa `fastapi`, `typer`, `sqlite3`, `sqlalchemy`, `src.application`, `src.adapters` (TID251).
- `src/application/` no importa `fastapi`, `typer`, `sqlite3`, `sqlalchemy`, `src.adapters`.
- `src/adapters/inbound/` no importa `sqlite3`, `sqlalchemy` ni repositorios concretos; usa `src.adapters.outbound.factory`.
- No imports relativos hacia padres (`..`) (TID252).
- `uv run ruff check src/` pasa en verde.
- `uv run pytest -v` pasa (4 escenarios spec 001 + escenarios spec 002).

## 4. Fase 0: Investigación (NEEDS CLARIFICATION resueltos)

Todas las clarifications de la sesión 2026-12-01 ya están en `spec.md`:
- Filtro de componente vacío o solo espacios → sin filtro (todos los activos).
- Componente inexistente/sin activos → vacío exitoso (total 0, breached 0, detalle []).
- Umbral de incumplimiento de SLA o escalamiento 75 % → se cuenta como incumplido/requiere escalamiento según reglas de dominio.
No quedan pendientes.

## 5. Fase 1: Diseño y Contratos (opcionales, no bloqueantes)

Los siguientes documentos de diseño son opcionales y no bloquean la implementación; se generan solo si se considera necesario para la trazabilidad:
- `data-model.md`: entidad `IncidenteActivo` (id, título, componente, severidad, estado, minutos_transcurridos, incumplido_sla, requiere_escalamiento).
- `contracts/`: contrato de `GET /api/v1/incidents/summary` y CLI `summary` (request/response).
- `quickstart.md`: escenario de validación end-to-end (API + CLI, mismo estado, mismos totales y detalle).
