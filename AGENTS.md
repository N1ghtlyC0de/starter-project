# AGENTS.md — IncidentOps starter project (Semana 1)

Python backend gestionado con `uv`. Ejecuta todo desde la raíz del repositorio
(`.../starter-project`). La **Constitución** (`docs/constitution.md`) prevalece sobre
este archivo ante cualquier conflicto.

## Setup

- Requisitos: Python >=3.10 y [`uv`](https://docs.astral.sh/uv/).
- `uv sync` crea `.venv` e instala las dependencias declaradas en `pyproject.toml` /
  `uv.lock` (FastAPI, Pydantic v2, Typer, uvicorn, tiktoken; desarrollo: pytest, httpx).
- `.venv/`, `__pycache__/`, `*.db`, `.env` están en `.gitignore`.

## Comandos (desde la raíz)

| Comando | Propósito |
|---|---|
| `uv run pytest -v` | Verificación principal: pruebas de aceptación BDD (4 escenarios de la spec 001). |
| `uv run python -m src.adapters.inbound.cli triage --incident-id ... --raw-text ...` | Triaje desde terminal (salida JSON; código `0` / `1`). |
| `uv run python -m src.domain.sla_calculator` | Aserts deterministas de SLA (P0/P1 24/7, P2/P3 horario hábil, escalamiento). |
| `uv run python -m src.domain.triage_rules` | Tabla de triaje de los 10 incidentes de `data/sample_incidents.json`. |
| `uv run python -m src.incident_repository --records 10000` | Benchmark SQLite (anti-patrón N+1 intencional). |
| `uv run python -m src.context_audit --symbol <nombre>` | Auditoría de tokens (fuerza bruta vs grep vs LSP/AST). |
| `uv run python -m src.context_audit --compare-formats` | Comparación de tokens JSON/YAML/CSV. |

Configuración de pytest en `pyproject.toml`: `pythonpath = ["."]`, `testpaths = ["tests"]`.

## entrypoints / imports

- Los módulos se ejecutan como `src.<module>`; los imports usan `from src.domain.models import ...`.
- `pyproject.toml` fija `[tool.uv] package = false`: el proyecto no se instala como paquete.

## Convenciones vigentes (verificadas)

- Arquitectura Hexagonal (ADR-003): núcleo puro en `src/domain/`; caso de uso compartido en
  `src/application/services.py` (`IncidentService.triage_incident`, `ValidationError`);
  adaptadores primarios en `src/adapters/inbound/` (API REST y CLI); adaptadores
  secundarios intercambiables en `src/adapters/outbound/`. Las dependencias apuntan hacia adentro.
- La validación de entradas vacías/solo espacios vive **solo** en `IncidentService`: la API
  la mapea a `422` y la CLI a código de salida `1`; no se duplica en los adaptadores.
- Usa `Optional[...]`, no `X | None` (compatibilidad con versiones <3.10).
- Contratos públicos intactos: no reescribir los tipos de dominio ni las firmas de
  `evaluate_sla_status`, `get_sla_rule_for_severity` o `classify_incident_report`.
- `src/domain/sla_calculator.py` debe ser determinista y puro: sin `datetime.now()`.

## Política de SLA (`src/domain/sla_calculator.py`, ADR-002)

- P0 (60 min) y P1 (240 min): calendario continuo 24/7.
- P2 (480 min) y P3 (1440 min): solo horario hábil, L–V 08:00–18:00 (600 min/día).
- `_calculate_business_minutes(start, end)`: iteración diaria O(D), acumula segundos y
  trunca una sola vez al final.
- `end_time = resolved_at or reference_time` congela el reloj.
- `requires_escalation = status != "RESOLVED" and resolved_at is None and elapsed >= 75%`.

## Triaje (`src/domain/triage_rules.py`)

- Severidades P0–P3; componentes y equipos son vocabularios cerrados (`src/domain/models.py`).
- Clasificar por impacto real, nunca por palabras de prisa ("hoy", "urgente" son trampas léxicas).
- Clave de duplicados: `<componente>:<categoría>` en minúsculas y kebab-case.
- Sin coincidencia: `P3`, `reporting-api`, `Platform-SRE`, rationale explícito.

## Estructura de directorios

- `src/domain/` — entidades y reglas de negocio puras.
- `src/application/` — casos de uso compartidos.
- `src/adapters/inbound/` — API REST (`api/`) y CLI (`cli.py`).
- `src/adapters/outbound/` — persistencia intercambiable (futura).
- `data/` — `sample_incidents.json` (10 incidentes).
- `docs/adr/` — ADRs; `000-template.md` es la plantilla MADR.
- `specs/` — especificaciones BDD por hito.
- `tests/` — pruebas de aceptación con pytest.
- `uv.lock` — no editar a mano; regenerar con `uv lock` si cambian dependencias.

## Referencias

- `docs/constitution.md` — constitución del proyecto (prevalece sobre este archivo).
- `docs/ROADMAP.md` — hitos H001–H004.
- `docs/adr/003-arquitectura-hexagonal.md` — decisión arquitectónica adoptada.
- `specs/001-triage-endpoint-manual.md` — contrato y escenarios BDD del H001.
