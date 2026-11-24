<!-- Sync Impact Report: 1.0.0 → 1.0.1; conciseness refinement
- Modified principles: I, II, III (streamlined; ADR-001/ADR-003 cited as existing)
- Removed: rationale, detailed Section 2, release/PR/tag rules, coverage rule, TODO(<CAMPO>) -->

# IncidentOps Constitution

## Core Principles

### I. Núcleo Determinista Único
Todo el motor de reglas de negocio reside únicamente en `src/domain/`
(`models.py`, `triage_rules.py`, `sla_calculator.py`) y no se duplica fuera del núcleo.
- `src/domain/` es puro: no importa frameworks, clientes de BD ni librerías de infraestructura.
- Vocabularios cerrados: severidades `P0`–`P3`; equipos (`Backend-Core`, `Platform-SRE`, `Data-DBA`, `Security-IAM`); estados (`OPEN`, `IN_PROGRESS`, `ESCALATION_REQUIRED`, `RESOLVED`).
- `P0`/`P1` operan 24/7; `P2`/`P3` en horario hábil L–V 08:00–18:00.
- Escalamiento preventivo al 75 % del SLA; persiste tras el incumplimiento.
- Clave de duplicados: `<componente>:<categoría>` en minúsculas y kebab-case.
- `sla_calculator.py` es determinista y puro: sin `datetime.now()`.
- Validación de entradas vacías/solo espacios solo en `IncidentService`; API → `422`, CLI → salida `1`.

### II. Arquitectura Hexagonal (ADR-003)
Las dependencias apuntan hacia adentro: adaptadores → aplicación → dominio, nunca al revés.
- `src/domain/` sin imports externos.
- Puertos secundarios con `typing.Protocol`.
- Adaptadores inbound: API REST (FastAPI + Pydantic v2), CLI (Typer), futuro MCP.
- Adaptadores outbound intercambiables vía `DATABASE_URL`; SQLite3 estándar por defecto, sin ORMs pesados.

### III. Gobernanza Técnica y Calidad
- Gestión con `uv`; Python >= 3.10.
- SQLite3 de la biblioteca estándar, sin ORMs pesados, conforme a ADR-001 hasta que otro ADR lo reemplace.
- `uv run ruff check src/` para verificar fronteras hexagonales.
- `uv run pytest -v` para pruebas BDD (`Given / When / Then`).
- Cualquier decisión estructural difícil de revertir requiere ADR (MADR) previo.

## Governance
- Esta Constitución prevalece sobre `AGENTS.md`, ADRs y scripts.
- Las enmiendas se registran con nueva versión y fecha de modificación.
- Versionado semántico: MAJOR.MINOR.PATCH.

**Version**: 1.0.1 | **Ratified**: 2026-11-24 | **Last Amended**: 2026-11-24
