<!-- Sync Impact Report: 1.3.0 → 1.4.0 (MINOR: principio V de seguridad de agentes en adaptadores, ADR-007)
- Added: V (Seguridad de Agentes en Adaptadores: guardrails fuera del dominio, delimitación obligatoria de contenido externo no confiable, mínimo privilegio por defecto, Quality Gate de cobertura y análisis estático S en CI)
- III ampliado: ADR-007 añadido a la lista de decisiones estructurales; Quality Gate CI explícito
- I, II y IV verificados sin cambios; Last Amended 2026-12-15
- Historial previo: 1.2.0 → 1.3.0 (MINOR: ADR-006 plataforma de evaluación), 1.1.0 → 1.2.0 (ADR-005 clasificador de triaje), 1.0.1 → 1.1.0 (ADR-001/ADR-004), 2026-12-01 -->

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
- ADR-007: la estrategia de seguridad y *guardrails* de agentes es una decisión
  estructural (requiere ADR). Todo *push* y *pull request* pasa por el Quality Gate
  de CI: `uv sync`, `ruff check src/ evals/ tests/`, `pytest` con cobertura
  `>= 80 %` sobre `src/domain/` y `src/application/`, análisis estático de seguridad
  `ruff --select S src/` y validación del perfil `eval` de Compose.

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

### V. Seguridad de Agentes en Adaptadores (ADR-007)
La lógica de seguridad de agentes vive en `src/adapters/`, nunca en `src/domain/`.
- El saneamiento de *prompts*, la delimitación XML de contenido externo y los pisos
  de seguridad deterministas residen en `src/adapters/outbound/agent_guardrails.py`;
  los controles de frontera (mínimo privilegio, autenticación, límites de entrada,
  manejo de errores sin fuga) residen en los adaptadores primarios
  (`src/adapters/inbound/`). `src/domain/` y `src/application/` siguen 100 % puros.
- **Delimitación obligatoria**: todo dato externo no confiable (reporte entrante,
  candidatos recuperados de `pgvector`, texto de incidentes devuelto por MCP) se
  envuelve y etiqueta como no confiable (`<untrusted_*>` para los agentes,
  `untrusted_content_warning` para el host MCP) antes de entregarse a un LLM o cliente;
  nunca se confía solo en las instrucciones del *prompt* (defensa en profundidad con
  piso de seguridad tras la decisión del modelo), sin provocar *over-blocking* de
  casos benignos.
- **Mínimo privilegio por defecto**: las operaciones peligrosas (escritura MCP vía
  `INCIDENTOPS_MCP_READONLY`, escritura HTTP) se restringen por configuración; la
  autenticación opcional por `X-API-Key` (`INCIDENTOPS_API_KEY`) usa comparación en
  tiempo constante.
- **Observabilidad opt-in**: las trazas MLflow viven en `src/adapters/outbound/`
  detrás de `MLFLOW_TRACING_ENABLED=false` por defecto, sin afectar pruebas ni CI.
- **Compuertas de calidad/seguridad en CI**: cobertura `>= 80 %` sobre dominio y
  aplicación y análisis estático `ruff --select S src/` son obligatorios en el
  Quality Gate; las pruebas negativas de seguridad son 100 % offline.

## Governance
- Esta Constitución prevalece sobre `AGENTS.md`, ADRs y scripts.
- Las enmiendas se registran con nueva versión y fecha de modificación.
- Versionado semántico: MAJOR.MINOR.PATCH.

**Version**: 1.4.0 | **Ratified**: 2026-11-24 | **Last Amended**: 2026-12-15
