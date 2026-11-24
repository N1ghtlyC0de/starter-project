---
name: hexagonal-architecture
description: Activar al diseñar, planificar o revisar código en `src/` para garantizar la Arquitectura Hexagonal (ADR-003): reglas de imports por capa, paridad REST/CLI y fronteras verificadas con Ruff.
---

# Arquitectura Hexagonal (ADR-003)

Aplica al diseñar, planificar o revisar código bajo `src/`. Las dependencias apuntan
siempre hacia adentro: `adapters` → `application` → `domain`, nunca al revés.

## 1. Reglas de imports por capa

| Capa | Puede importar | No puede importar |
|---|---|---|
| `src/domain/` | Solo `stdlib` (`datetime`, `typing`, …) | frameworks, HTTP/FastAPI, BD/`sqlite3`, ORMs, `src.application`, `src.adapters`; cero imports de capas externas |
| `src/application/` | `stdlib` y `src.domain` | FastAPI, Typer, `sqlite3`, ORMs, `src.adapters` |
| `src/adapters/inbound/` | `src.application` (`IncidentService`, puertos) y `src.adapters.outbound.factory` | drivers de BD ni repositorios concretos directamente; lógica de negocio (siempre delega en `IncidentService`) |
| `src/adapters/outbound/` | `src.application` (puertos) y `stdlib`; implementa `IncidentRepositoryPort` | `src.adapters.inbound`, frameworks HTTP/CLI |

Regla de oro: toda regla de negocio vive en `src/domain/`; los adaptadores solo traducen
entrada/salida y delegan en el caso de uso.

## 2. Paridad obligatoria entre adaptadores primarios

REST y CLI son dos caras del mismo caso de uso. Toda acción nueva debe invocar
`IncidentService` (p. ej. `triage_incident`) y producir el mismo resultado. No se acepta
lógica de triaje/SLA duplicada en un adaptador: si REST y CLI difieren, es un defecto.
La validación de entradas vacías o solo espacios vive únicamente en `IncidentService`
(API → `422`, CLI → código de salida `1`).

## 3. Verificación estática de fronteras (Ruff)

Configuración en `pyproject.toml`: `select = ["E4", "E7", "E9", "F", "TID"]`.

- `TID251` (`banned-api`): impide los imports prohibidos según la capa.
- `TID252` (`ban-relative-imports = "parents"`): prohíbe imports relativos hacia padres.

`ruff.toml` jerárquicos (se apilan sobre la configuración raíz):

- `src/domain/ruff.toml`: banea `fastapi`, `typer`, `sqlite3`, `sqlalchemy`, `src.application`, `src.adapters`.
- `src/application/ruff.toml`: banea `fastapi`, `typer`, `sqlite3`, `sqlalchemy`, `src.adapters`.
- `src/adapters/inbound/ruff.toml`: banea `sqlite3`, `sqlalchemy` y repositorios concretos; exige `src.adapters.outbound.factory`.

Ejecutar siempre `uv run ruff check src/`: debe pasar en verde antes de fusionar.
