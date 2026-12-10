<!-- Sync Impact Report: 1.2.0 → 1.3.0 (MINOR: regla ADR-006 de plataforma de evaluación de agentes)
- Added: IV (Evaluación de Agentes fuera del núcleo: evals/, perfil eval, mlflow prohibido por Ruff, scorers deterministas + LLM-as-a-Judge, auditoría humana)
- III ampliado: ADR-006 añadido a la lista de decisiones estructurales
- I y II verificados sin cambios; Last Amended 2026-12-10
- Historial previo: 1.1.0 → 1.2.0 (MINOR: ADR-005 clasificador de triaje), 1.0.1 → 1.1.0 (ADR-001/ADR-004), 2026-12-01 -->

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
- ADR-005: el triaje determinista (`classify_incident_report`) deja de ser el único clasificador y pasa a ser la **línea base y el fallback** detrás de `TriageClassifierPort`; `src/domain/` sigue 100 % puro y determinista (sin LLM, LangGraph ni SDK de MCP).

### II. Arquitectura Hexagonal (ADR-003)
Las dependencias apuntan hacia adentro: adaptadores → aplicación → dominio, nunca al revés.
- `src/domain/` sin imports externos.
- Puertos secundarios con `typing.Protocol`.
- Adaptadores inbound: API REST (FastAPI + Pydantic v2), CLI (Typer), futuro MCP.
- Adaptadores outbound intercambiables vía `DATABASE_URL`; SQLite3 estándar por defecto, sin ORMs pesados.

### III. Gobernanza Técnica y Calidad
- Gestión con `uv`; Python >= 3.10.
- Persistencia: ADR-001 fija SQLite3 de la biblioteca estándar como motor por defecto
  y de desarrollo, sin ORMs pesados; ADR-004 añade `psycopg[binary]` (driver, no ORM)
  para PostgreSQL, con selección dual vía `DATABASE_URL`.
- `uv run ruff check src/` para verificar fronteras hexagonales.
- `uv run pytest -v` para pruebas BDD (`Given / When / Then`).
- Cualquier decisión estructural difícil de revertir requiere ADR (MADR) previo.
- ADR-005: todo clasificador de triaje con IA reside únicamente en
  `src/adapters/outbound/` implementando `TriageClassifierPort`, con un fallback
  determinista garantizado al núcleo y pruebas automatizadas 100 % offline (sin
  red, Docker ni LLM real); `src/domain/` y `src/application/` no importan
  LangGraph, LangChain, clientes LLM ni el SDK de MCP.
- ADR-006: la plataforma de evaluación es MLflow 3 autohospedado bajo el perfil
  `eval` de `docker-compose.yml`; es una decisión estructural y requiere ADR.

### IV. Evaluación de Agentes fuera del Núcleo (ADR-006)
Todo el código de evaluación reside en `evals/`, nunca en `src/`.
- `mlflow` queda prohibido por Ruff (`TID251`) en `src/domain/`, `src/application/`
  y `src/adapters/inbound/`; la dirección de dependencia es siempre `evals/ → src/`.
- Las evaluaciones se ejecutan contra contenedores dedicados del perfil `eval`
  (`db-eval` pgvector en :5433, `mlflow` en :5000) y **nunca** alteran la base
  operativa `db` (:5432); una guarda explícita exige base de nombre terminado en
  `_eval` y distinta de `DATABASE_URL`.
- Toda evaluación combina **scorers deterministas** sobre contratos estructurados
  (severidad, equipo, decisión de duplicado, estrategia) con un **LLM-as-a-Judge**
  parametrizado por `GEMINI_JUDGE_MODEL` (distinto de `GEMINI_MODEL`, con
  `generate_rationale_first=True`), más pruebas unitarias 100 % offline en `tests/`
  y auditoría periódica del juez contra juicio humano.

## Governance
- Esta Constitución prevalece sobre `AGENTS.md`, ADRs y scripts.
- Las enmiendas se registran con nueva versión y fecha de modificación.
- Versionado semántico: MAJOR.MINOR.PATCH.

**Version**: 1.3.0 | **Ratified**: 2026-11-24 | **Last Amended**: 2026-12-10
