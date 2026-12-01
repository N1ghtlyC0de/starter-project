# AGENTS.md — IncidentOps (Semana 2, SDD con Spec Kit)

Python backend gestionado con `uv`. Ejecuta todo desde la raíz del repositorio
(`.../starter-project`). La **Constitución oficial** (`.specify/memory/constitution.md`)
prevalece sobre este archivo ante cualquier conflicto.

## Setup

- Requisitos: Python >=3.10 y [`uv`](https://docs.astral.sh/uv/).
- `uv sync` crea `.venv` e instala dependencias de `pyproject.toml` / `uv.lock`
  (FastAPI, Pydantic v2, Typer, uvicorn, tiktoken; desarrollo: pytest, httpx, ruff).
- `.venv/`, `__pycache__/`, `*.db`, `.env`, `progress_snapshot.md` están en `.gitignore`.

## Comandos (desde la raíz)

| Comando | Propósito |
|---|---|
| `uv run pytest -v` | Verificación principal: 4 escenarios spec 001 + 5 pruebas spec 002 + verificación del puerto. |
| `uv run ruff check src/` | Fronteras hexagonales (E4/E7/E9/F/TID) en verde. |
| `uv run python -m src.adapters.inbound.cli triage --incident-id ... --raw-text ...` | Triaje (JSON; código `0` / `1`). |
| `uv run python -m src.adapters.inbound.cli summary [--component ...] [--reference-time ...]` | Resumen de activos (JSON; código `0`). |
| `uv run python -m src.domain.sla_calculator` | Aserts deterministas de SLA (P0/P1 24/7, P2/P3 hábil, escalamiento). |
| `uv run python -m src.domain.triage_rules` | Tabla de triaje de los 10 incidentes de `data/sample_incidents.json`. |
| `uv run python -m src.incident_repository --records 10000` | Benchmark SQLite heredado (anti-patrón N+1 intencional). |
| `uv run python -m src.context_audit --symbol <nombre>` | Auditoría de tokens (fuerza bruta vs grep vs LSP/AST). |
| `uv run python -m src.context_audit --compare-formats` | Comparación de tokens JSON/YAML/CSV. |

Configuración de pytest en `pyproject.toml`: `pythonpath = ["."]`, `testpaths = ["tests"]`.

## entrypoints / imports

- Los módulos se ejecutan como `src.<module>`; los imports usan `from src.domain.models import ...`.
- `pyproject.toml` fija `[tool.uv] package = false`: el proyecto no se instala como paquete.

## Convenciones vigentes (verificadas)

- Arquitectura Hexagonal (ADR-003): `adapters → application → domain`, nunca al revés.
  - `src/application/ports.py`: `IncidentRepositoryPort` (`typing.Protocol`, `@runtime_checkable`)
    con `save_incident`, `get_incident`, `find_open_duplicates`, `list_active_incidents`, `check_health`.
  - `src/application/services.py`: `IncidentService` orquesta `triage_incident` y
    `get_active_incidents_summary(component_filter, reference_time)`; el repositorio se inyecta
    por constructor y lo construyen los adaptadores inbound vía `outbound.factory.build_repository()`.
  - `src/adapters/outbound/`: `sqlite_repository.py` (implementa el puerto, migración de
    `src/incident_repository.py`) y `factory.py` (`DATABASE_URL`, default `sqlite:///:memory:`).
  - `src/adapters/inbound/`: API REST (`api/app.py`, `api/schemas.py`) y CLI (`cli.py`).
- Validación de entradas vacías/solo espacios solo en `IncidentService`: API → `422`, CLI → `1`.
- Usa `Optional[...]`, no `X | None` (compatibilidad con versiones <3.10).
- Contratos públicos intactos: no reescribir las firmas de `evaluate_sla_status`,
  `get_sla_rule_for_severity` o `classify_incident_report`.
- `src/domain/sla_calculator.py` es determinista y puro: sin `datetime.now()`.

## Política de SLA (`src/domain/sla_calculator.py`, ADR-002)

- P0 (60 min) y P1 (240 min): calendario continuo 24/7.
- P2 (480 min) y P3 (1440 min): solo horario hábil, L–V 08:00–18:00 (600 min/día).
- `end_time = resolved_at or reference_time` congela el reloj.
- `is_breached = elapsed_minutes > max_resolution_minutes` (el límite exacto NO incumple).
- `requires_escalation = status != "RESOLVED" and resolved_at is None and elapsed >= 75%`.

## Resumen de activos (spec 002)

- `GET /api/v1/incidents/summary?component=&reference_time=` y CLI `summary [--component] [--reference-time]`.
- Activos = `OPEN` / `IN_PROGRESS`; `RESOLVED` excluido. Filtro vacío/solo espacios = sin filtro.
- Respuesta: `total_active`, `breached_count`, `incidents` (`title`, `component`, `severity`,
  `status`, `elapsed_minutes`, `requires_escalation`). Vacío = 200 con `0`, `0`, `[]`.

## Configuración Ruff (fronteras)

- `pyproject.toml`: `[tool.ruff.lint] select = ["E4","E7","E9","F","TID"]`;
  `ban-relative-imports = "parents"`.
- `ruff.toml` jerárquicos (con `extend`) en `src/domain/`, `src/application/` y
  `src/adapters/inbound/`: TID251 `banned-api` por capa y TID252.

## Estructura de directorios

- `src/domain/` — entidades y reglas de negocio puras.
- `src/application/` — puertos (`ports.py`) y casos de uso compartidos (`services.py`).
- `src/adapters/inbound/` — API REST (`api/`) y CLI (`cli.py`).
- `src/adapters/outbound/` — persistencia intercambiable (`sqlite_repository.py`, `factory.py`).
- `data/` — `sample_incidents.json` (10 incidentes).
- `docs/adr/` — ADRs; `000-template.md` es la plantilla MADR.
- `specs/NNN-*/` — `spec.md`, `plan.md`, `tasks.md` por hito.
- `tests/` — pruebas de aceptación con pytest.
- `uv.lock` — no editar a mano; regenerar con `uv lock` si cambian dependencias.

## Referencias

- `.specify/memory/constitution.md` — constitución oficial (prevalece).
- `docs/ROADMAP.md` — hitos H001–H004.
- `docs/adr/003-arquitectura-hexagonal.md` — decisión arquitectónica adoptada (ADR-001: SQLite stdlib).
- `specs/001-triage-endpoint-manual.md` y `specs/002-active-incidents-summary/` — contratos y BDD.
