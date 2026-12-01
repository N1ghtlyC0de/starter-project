# Plan de Implementación — Hito 003: Ciclo de vida, duplicados y SLA

**Branch**: `003-incident-lifecycle-sla` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

**Input**: `specs/003-incident-lifecycle-sla/spec.md` (5 escenarios BDD; contrato POST `/api/v1/incidents`, GET `/api/v1/incidents/{incident_id}/sla`, CLI `create`/`sla`; clarificaciones: duplicado `OPEN` + más antiguo, UTC naive, 409 si ID ya existe)

## Summary

Registrar incidentes de forma persistente reutilizando el triaje determinista, detectar duplicados abiertos y auditar el SLA en un instante de referencia explícito, con paridad REST/CLI. Sin dependencias nuevas: se reutiliza el puerto `IncidentRepositoryPort` y el adaptador SQLite del hito 002.

## Technical Context

- **Language/Version**: Python >= 3.10 (3.12 en el entorno), gestionado con `uv`.
- **Primary Dependencies**: FastAPI + Pydantic v2, Typer, sqlite3 (stdlib); pytest, httpx, ruff (dev). Sin `uv add`.
- **Storage**: SQLite tras `IncidentRepositoryPort`; columnas `recommended_team` y `duplicate_group_key` e índice `idx_incidents_dup_key (duplicate_group_key, status)`.
- **Testing**: `pytest` BDD (`Given/When/Then`), `TestClient` y `CliRunner`, storage aislado por prueba.
- **Target Platform**: servidor Linux / CLI local; misma app para HTTP y terminal.
- **Project Type**: servicio web + CLI sobre arquitectura hexagonal (ADR-003).
- **Performance Goals**: No aplica; se prioriza determinismo y trazabilidad.
- **Constraints**: dominio puro sin `datetime.now()`; firmas públicas de `evaluate_sla_status`, `get_sla_rule_for_severity` y `classify_incident_report` intactas; fronteras verificadas con Ruff.
- **Scale/Scope**: 5 escenarios de aceptación; sin migraciones ni concurrencia distribuida.

## Constitution Check

- **I. Núcleo Determinista Único**: la clasificación viene de `src/domain/triage_rules.py`; el SLA de `src/domain/sla_calculator.py`; la normalización de zonas se añade como helper interno del dominio, sin duplicar reglas en adaptadores. ✓
- **II. Arquitectura Hexagonal (ADR-003)**: `IncidentService` orquesta; los adaptadores solo traducen entrada/salida y usan `src.adapters.outbound.factory`; el repositorio concrete queda fuera de inbound. ✓
- **III. Gobernanza Técnica y Calidad**: sin cambios estructurales que requieran nuevo ADR (ADR-001/003 vigentes); validación vacía solo en `IncidentService` (API 422, CLI 1); `ruff`/`pytest` como gates. ✓

**Gates** (error si se violan): imports `adapters → application → domain`, nunca al revés; sin imports relativos hacia padres; `uv run ruff check src/` y `uv run pytest -v` en verde; paridad REST/CLI.

## Project Structure

Documentación de esta feature: `spec.md`, `plan.md`, `tasks.md`, `checklists/requirements.md`. No se generan `research.md`, `data-model.md`, `contracts/` ni `quickstart.md`: todas las ambigüedades quedaron resueltas en `clarify` y el diseño está fijado por ADR-003; se evita verbosidad innecesaria.

```text
src/domain/models.py                       # Incident: recommended_team y duplicate_group_key (Optional)
src/domain/sla_calculator.py               # helper interno de normalización naive/aware; firmas públicas intactas
src/application/ports.py                   # puerto sin cambios (ya expone find_open_duplicates/get_incident)
src/application/services.py                # create_incident, evaluate_incident_sla, IncidentNotFoundError
src/adapters/outbound/sqlite_repository.py # columnas, índice idx_incidents_dup_key, mapeo de nuevos campos
src/adapters/inbound/api/schemas.py        # CreateIncidentRequest, IncidentCreatedResponse, SLAEvaluationResponse
src/adapters/inbound/api/app.py            # POST /api/v1/incidents, GET .../sla (404/422)
src/adapters/inbound/cli.py                # comandos create y sla (JSON, códigos 0/1)
tests/test_spec_003_lifecycle_sla.py       # 5 escenarios BDD + cobertura de clarificaciones
```

**Structure Decision**: se conserva la estructura hexagonal existente del hito 002; no se crean capas nuevas.

## Fases

1. **Dominio y aplicación (fundacional)**: ampliar `Incident`, normalizar marcas y definir `IncidentNotFoundError`; los casos de uso `create_incident` y `evaluate_incident_sla` se implementan dentro de US1 y US2 respectivamente.
2. **Persistencia**: columnas, índice y mapeo en el repositorio SQLite.
3. **Adaptadores inbound**: esquemas, rutas y comandos CLI con paridad.
4. **Pruebas y verificación**: 5 escenarios BDD; ruff y pytest en verde.

## Complexity Tracking

Sin violaciones de la Constitución: no se requiere justificación adicional.
