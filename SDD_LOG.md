# Bitácora de Desarrollo Guiado por Especificaciones — Semana 2 (`SDD_LOG.md`)

**Estudiante(s)**: Pablo Esteban Olaya Arias  
**Fecha**: `2026-11-24`  
**Modelos Utilizados en OpenCode (Plan/Razonamiento vs. Build/Implementación)**: `Hy4 flash free` (Plan/Razonamiento) y `Nemotron 3.5 Super VL free` (Build/Implementación)

---

## 1. Elicitación con `/speckit.clarify` y Auditoría con `/speckit.analyze`

### 1.1 Feature `003-incident-lifecycle-sla`

- **Ambigüedades y casos borde detectados con `/speckit.clarify`**:
  1. **Estado y desempate de duplicados abiertos**: Un incidente detectado como duplicado abierto se persiste igualmente con estado `OPEN` (sin descartarse) y `duplicate_of` apunta al incidente abierto más antiguo por `created_at`, usando `incident_id` como criterio de desempate; los incidentes `RESOLVED` se excluyen explícitamente.
  2. **Comparación temporal *aware* vs. *naive***: Para evitar errores de tipo al comparar `created_at` y `reference_time` cuando solo una marca incluye zona horaria, toda marca *aware* se convierte a UTC y se despoja de zona (*naive*), mientras que las marcas *naive* se interpretan como UTC antes de evaluar SLA o validar `reference_time < created_at`.
  3. **Colisión de `incident_id` proporcionado**: Si el cliente envía un `incident_id` que ya existe en el repositorio, el sistema rechaza la operación con HTTP `409 Conflict` (código `1` en CLI) en lugar de sobrescribir silenciosamente el incidente previo.

- **Hallazgos o validaciones de `/speckit.analyze` antes de implementar**:
  - Verificaciones confirmadas en el repositorio final: cobertura completa de los 5 escenarios BDD en `tasks.md` (`T001`–`T016`), preservación intacta de las firmas públicas de `evaluate_sla_status`, `get_sla_rule_for_severity` y `classify_incident_report`, incorporación del helper interno `normalize_to_naive_utc` sin introducir `datetime.now()` en `src/domain/sla_calculator.py`, y creación del índice `idx_incidents_dup_key (duplicate_group_key, status)` en SQLite.
  - Validación de consistencia y riesgos resueltos antes de codificar: alineación entre `plan.md` y `tasks.md` para ubicar `create_incident` y `evaluate_incident_sla` dentro de US1 y US2 (manteniendo `IncidentNotFoundError` en la fase fundacional), reutilización sin cambios del puerto `IncidentRepositoryPort`, adición segura de columnas nuevas en bases SQLite previas (`_ensure_columns`), diferenciación explícita entre `409 Conflict` (ID existente) y `422` (campos vacíos o `reference_time < created_at`), y secuenciación de `T007`/`T011` sobre `schemas.py` para evitar conflictos de edición.

### 1.2 Feature `004-postgres-container-runtime`

- **Ambigüedades y RNF aclarados antes de diseñar PostgreSQL/Compose** *(confirmados en `specs/004-postgres-container-runtime/spec.md`, sesión `2026-12-01`)*:
  1. **Paridad de error en CLI `health` y acotamiento de fallos (FR-002, FR-003, RNF-004)**: Ante indisponibilidad de la base de datos, `GET /health` responde HTTP `503` con `{"status": "error", "database": "unavailable"}` y la CLI `health` imprime exactamente ese mismo JSON en `stdout` con código de salida `1`. Además, `PostgresIncidentRepository` fija `connect_timeout=3` s y captura `psycopg.Error` devolviendo `False` sin filtrar trazas ni credenciales.
  2. **Normalización y validación estricta de `DATABASE_URL` (FR-004)**: Si `DATABASE_URL` está ausente, vacía o contiene solo espacios, el sistema usa `sqlite:///:memory:`. Se aceptan `sqlite:///`, `postgresql://` y el alias estándar `postgres://` (normalizado a `postgresql://`); cualquier otro esquema (p. ej. `mysql://`) falla rápido con `ValueError`.
  3. **Reproducibilidad, credenciales e idempotencia en contenedores (FR-006, RNF-003)**: En `docker-compose.yml`, las credenciales de PostgreSQL son parametrizables mediante variables de entorno con valores por defecto de desarrollo local (`${POSTGRES_USER:-incidentops}`, `${POSTGRES_PASSWORD:-incidentops}`, `${POSTGRES_DB:-incidentops}`), los datos persisten en el volumen nombrado `postgres_data` y las tablas/índices/políticas se inicializan de forma idempotente (`CREATE TABLE IF NOT EXISTS`, `CREATE INDEX IF NOT EXISTS`, `INSERT ... ON CONFLICT DO UPDATE`).

- **Hallazgos reales de `/speckit.analyze` corregidos antes de implementar `004`**:
  1. **I1 (HIGH — Inconsistencia / Disponibilidad)**: Inicializar el esquema en `PostgresIncidentRepository.__init__` habría provocado fallos de conexión durante la construcción del repositorio cuando `db` está caída, impidiendo que `/health` devolviera `503` o CLI `health` devolviera código `1` y rompiendo la instanciación sin servidor externo (RNF-005). Se corrigió cambiando a inicialización perezosa e idempotente (`_ensure_schema`) en la primera operación de datos, dejando `check_health()` libre para ejecutar `SELECT 1` con `connect_timeout=3`.
  2. **U1 (MEDIUM — Seguridad de dialecto PostgreSQL)**: Reutilizar la cláusula SQLite `(%s IS NULL OR component = %s)` en `psycopg` puede lanzar `IndeterminateDatatype` cuando `component_filter` es `None`. Se corrigió en `plan.md` y `tasks.md` (`T008`) dividiendo `list_active_incidents` en dos consultas parametrizadas `%s` explícitas (con y sin filtro de componente).

---

## 2. Comparación Crítica: SDD Manual (Iteración 1) vs. GitHub Spec Kit (Iteración 2 y Retos)

| Dimensión Comparada | SDD Manual (Iteración 1: `001`) | GitHub Spec Kit (Iteración 2 y Retos: `002`–`004`) |
| :--- | :--- | :--- |
| **Separación *QUÉ* vs. *CÓMO* vs. *TAREAS*** | Todo convive en un único archivo corto (`specs/001-triage-endpoint-manual.md`, 43 líneas) con objetivo, contratos HTTP/CLI y 4 escenarios BDD; el diseño técnico y el orden de implementación quedan implícitos en la conversación. | Separación explícita en tres artefactos por hito (`spec.md` = QUÉ observable, `plan.md` = CÓMO técnico y compuertas constitucionales, `tasks.md` = secuencia verificable por historia de usuario con trazabilidad `T001`–`T016`). |
| **Gestión de ambigüedades (`/speckit.clarify`)** | Reactiva y ad hoc: los bordes se aclaran como notas breves en el texto (p. ej. la nota sobre `502` sin indisponibilidad global) sin un protocolo formal de preguntas previas al diseño. | Estructurada antes de planificar: marcadores `[NEEDS CLARIFICATION]` acotados y sección `## Clarifications` versionada por sesión (3 decisiones en `002`, 3 en `003`, 3 en `004`) que eliminan suposiciones antes de escribir código. |
| **Consistencia contra la Constitución (`/speckit.analyze`)** | Revisión manual informal; fácil omitir una restricción transversal o un detalle de contrato entre capas. | Auditoría sistemática de solo lectura cruzando `spec.md`, `plan.md`, `tasks.md` y `.specify/memory/constitution.md` antes de implementar; permitió atrapar defectos reales (como `I1` y `U1` en H004) antes de tocar `src/`. |
| **Riesgo de verbosidad / exceso de Markdown** | Muy bajo (43 líneas totales), a costa de no dejar registro explícito de plan técnico, descomposición de tareas ni historial de clarificaciones. | Moderado a alto si se generan todos los artefactos opcionales del *toolkit* (`research.md`, `data-model.md`, `contracts/`, `quickstart.md`). Requiere curaduría activa: en `002`–`004` se contuvo a 195, 244 y 248 líneas por hito (`spec`+`plan`+`tasks`, 687 líneas en total). |

- **Análisis basado en MartinFowler.com (Birgitta Böckeler)**:
  1. **Ubicación de *IncidentOps* en los niveles de Böckeler (*Spec-first*, *Spec-anchored*, *Spec-as-source*)**:
     *IncidentOps* se ubica en **Spec-anchored** (con rasgos prácticos de transición desde **Spec-first**). No es *Spec-as-source* porque el código Python en `src/` no se regenera desde cero a partir del Markdown en cada cambio, sino que los humanos y agentes editan y evolucionan directamente el código fuente. Sin embargo, supera el nivel puramente *Spec-first* (donde la spec se descarta al terminar el código) porque las especificaciones en `specs/001`–`004`, los ADRs y `.specify/memory/constitution.md` permanecen vivos como fuente de verdad verificable: cada escenario BDD se mapea 1:1 a pruebas `test_bdd_*` en `tests/test_spec_XXX_*.py` y las reglas arquitectónicas se verifican continuamente con `uv run ruff check src/`.
  2. **Técnicas aplicadas contra las "montañas de Markdown"**:
     - **Hoja de ruta mínima**: `docs/ROADMAP.md` se mantuvo en 8 líneas (tabla H001–H004 sin párrafos narrativos) y `.specify/memory/constitution.md` en 41 líneas (< 50).
     - **Poda deliberada de artefactos opcionales**: En `002`, `003` y `004` se omitieron `research.md`, `data-model.md`, `contracts/` y `quickstart.md` porque las decisiones estructurales ya estaban fijadas en ADR-001/002/003/004 y las ambigüedades en `## Clarifications` de `spec.md`, evitando duplicar la misma información en cuatro archivos distintos.
     - **Curaduría en `clarify`/`plan`/`tasks`**: Limitar `clarify` a 3 preguntas de alto impacto (sin preguntas estilísticas) y mantener `plan.md` (~50–61 líneas) y `tasks.md` (~47–74 líneas) revisables en menos de dos minutos por un humano.
     - **Verificación determinista ejecutable**: Trasladar la verificación final del texto a compuertas objetivas (`uv run ruff check src/` para fronteras y `uv run pytest -v` con 18 pruebas deterministas), evitando depender de inspecciones manuales sobre documentación extensa.

---

## 3. *Commands* vs. *Agent Skills*, Arquitectura Hexagonal, ADRs y Uso de *Reasoning*

- **Diferencia entre *Commands* (`/speckit.*`) y *Agent Skills* (`hexagonal-architecture`, `bdd-acceptance`, `adr-writer`) y orden causal `ADR → Constitución → Hito`**:
  - Los **Commands** (`.opencode/commands/speckit.*.md`) definen *flujos de trabajo procedimentales* invocados explícitamente en una etapa del ciclo SDD (`specify`, `clarify`, `plan`, `tasks`, `analyze`, `implement`): dictan el orden de pasos, scripts de soporte y formato de salida.
  - Las **Agent Skills** (`.opencode/skills/*/SKILL.md`) encapsulan *conocimiento especializado y estándares de calidad transversales* que OpenCode/el agente descubre por su descripción y carga bajo demanda únicamente cuando la tarea toca ese dominio (p. ej. `hexagonal-architecture` al tocar `src/`, `bdd-acceptance` al redactar escenarios o pruebas en `tests/`, `adr-writer` al crear o revisar ADRs en `docs/adr/`), sin saturar el contexto en tareas ajenas.
  - Seguir el orden causal **ADR → Constitución → Hito** fue indispensable porque la Constitución prevalece sobre planes y código y `/speckit.analyze` marca como `CRITICAL` cualquier contradicción con ella:
    - En clase, formalizar `ADR-003` (Arquitectura Hexagonal) antes de la Constitución permitió que H002 y H003 nacieran con puertos, `IncidentService` y fronteras Ruff verificables.
    - En el Reto 2, crear `ADR-004` (sustituyendo parcialmente la restricción de "solo `sqlite3` sin dependencias externas" de `ADR-001`) y enmendar `.specify/memory/constitution.md` a `v1.1.0` *antes* de especificar H004 garantizó que incorporar `psycopg[binary]` (driver, no ORM) y Docker Compose fuera legítimo y auditable, en vez de violar la Constitución vigente.

- **Valor de la Arquitectura Hexagonal**:
  - Al concentrar las reglas de negocio puras en `src/domain/` y orquestar los casos de uso (`triage_incident`, `create_incident`, `evaluate_incident_sla`, `get_active_incidents_summary`, `check_health`) en `IncidentService` sobre el puerto `IncidentRepositoryPort` (`typing.Protocol`), los adaptadores primarios (FastAPI y Typer) comparten exactamente la misma validación y lógica de negocio con paridad garantizada.
  - Al agregar `PostgresIncidentRepository` en `src/adapters/outbound/postgres_repository.py` y conectarlo vía `factory.create_repository` usando `DATABASE_URL`, **no se modificó una sola línea de `src/domain/`** ni de las reglas de triaje/SLA. Además, las reglas `TID251`/`TID252` de Ruff aseguran de forma estática que `psycopg` y `sqlite3` permanezcan confinados a `src/adapters/outbound/`.
  - Esta misma frontera prepara la incorporación futura de un adaptador **MCP** en `src/adapters/inbound/` (invocando `IncidentService` y `factory.create_repository`) sin alterar el dominio ni los repositorios existentes.

- **Uso intencional de *Reasoning / Extended Thinking* en OpenCode**:
  - **Mayor valor del razonamiento extendido**: En `/speckit.clarify`, `/speckit.plan` y `/speckit.analyze`, donde las decisiones tienen alto costo de retrabajo si se pasan por alto casos borde (normalización *aware*/*naive* UTC, desempate de duplicados, inicialización perezosa de esquema para que `/health` devuelva `503`, y la diferencia de dialecto PostgreSQL con `None` en `psycopg`).
  - **Mayor eficiencia de un modelo rápido**: En `/speckit.implement`, una vez que `spec.md`, `plan.md` y `tasks.md` ya acotaron firmas, rutas, esquemas y escenarios BDD, la ejecución mecánica de tareas respaldada por `ruff` y `pytest` se beneficia de menor latencia.
  - **Configuración aplicada en OpenCode**: Se utilizó `Hy4 flash free` para las fases de razonamiento (`/speckit.clarify`, `/speckit.plan`, `/speckit.analyze`) —donde aportó mayor precisión al detectar casos borde, inconsistencias entre artefactos y restricciones de la Constitución antes de escribir código— y `Nemotron 3.5 Super VL free` para la construcción/implementación (`/speckit.implement`), donde resultó más ágil ejecutar tareas ya acotadas en `tasks.md` validando cada incremento con `ruff` y `pytest`.

---

## 4. Evidencia de Verificación Determinista

- **Análisis estático de fronteras hexagonales (`uv run ruff check src/`)**:
```text
All checks passed!
```

- **Salida completa de `uv run pytest -v`**:
```text
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- /mnt/c/Users/pabli/github/starter-project/.venv/bin/python
cachedir: .pytest_cache
rootdir: /mnt/c/Users/pabli/github/starter-project
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0
collecting ... collected 18 items

tests/test_spec_001_triage.py::test_http_payments_502_returns_p0 PASSED  [  5%]
tests/test_spec_001_triage.py::test_http_locked_account_does_not_false_positive_p0 PASSED [ 11%]
tests/test_spec_001_triage.py::test_http_blank_inputs_return_422 PASSED  [ 16%]
tests/test_spec_001_triage.py::test_cli_parity_and_blank_input PASSED    [ 22%]
tests/test_spec_002_summary.py::test_bdd_escenario_1_resumen_global_sin_resolved PASSED [ 27%]
tests/test_spec_002_summary.py::test_bdd_escenario_2_filtro_por_componente PASSED [ 33%]
tests/test_spec_002_summary.py::test_bdd_escenario_3_caso_vacio PASSED   [ 38%]
tests/test_spec_002_summary.py::test_bdd_escenario_4_paridad_cli_api PASSED [ 44%]
tests/test_spec_002_summary.py::test_sqlite_repository_cumple_incident_repository_port PASSED [ 50%]
tests/test_spec_003_lifecycle_sla.py::test_bdd_escenario_1_registro_sin_duplicados PASSED [ 55%]
tests/test_spec_003_lifecycle_sla.py::test_bdd_escenario_2_duplicado_abierto_ignora_resuelto PASSED [ 61%]
tests/test_spec_003_lifecycle_sla.py::test_bdd_escenario_3_auditoria_sla_determinista PASSED [ 66%]
tests/test_spec_003_lifecycle_sla.py::test_bdd_escenario_4_sla_inexistente_y_referencia_invalida PASSED [ 72%]
tests/test_spec_003_lifecycle_sla.py::test_bdd_escenario_5_paridad_cli_api PASSED [ 77%]
tests/test_spec_004_runtime_health.py::test_bdd_escenario_1_health_ok_http_y_cli PASSED [ 83%]
tests/test_spec_004_runtime_health.py::test_bdd_escenario_2_health_unavailable_http_y_cli PASSED [ 88%]
tests/test_spec_004_runtime_health.py::test_bdd_escenario_3_seleccion_dual_sqlite_postgresql_y_puerto PASSED [ 94%]
tests/test_spec_004_runtime_health.py::test_bdd_escenario_4_orquestacion_contenedores_api_y_db PASSED [100%]

=============================== warnings summary ===============================
.venv/lib/python3.12/site-packages/fastapi/testclient.py:1
  /mnt/c/Users/pabli/github/starter-project/.venv/lib/python3.12/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
======================== 18 passed, 1 warning in 1.34s =========================
```

- **Evidencia de CLI Typer y containerización (`docker compose config` / `docker compose up --build`)**:
```text
$ uv run python -m src.adapters.inbound.cli triage --incident-id INC-1001 --raw-text "URGENTE: El gateway de pagos devuelve HTTP 502 Bad Gateway en todas las transacciones con tarjeta de crédito desde hace 12 minutos. Ningún comercio puede cobrar."
{"incident_id": "INC-1001", "severity": "P0", "component": "payments-gateway", "recommended_team": "Backend-Core", "duplicate_group_key": "payments-gateway:http-502", "rationale": "Indisponibilidad crítica de pagos con error HTTP 502 afectando transacciones de clientes.", "consistency_ratio": 1.0}
# exit code: 0

$ uv run python -m src.adapters.inbound.cli create --title "Caída de pagos" --raw-text "URGENTE: El gateway de pagos devuelve HTTP 502 Bad Gateway en todas las transacciones con tarjeta de crédito desde hace 12 minutos. Ningún comercio puede cobrar." --incident-id INC-DEMO1 --created-at 2026-11-09T08:00:00
{"incident_id": "INC-DEMO1", "title": "Caída de pagos", "component": "payments-gateway", "severity": "P0", "recommended_team": "Backend-Core", "duplicate_group_key": "payments-gateway:http-502", "rationale": "Indisponibilidad crítica de pagos con error HTTP 502 afectando transacciones de clientes.", "consistency_ratio": 1.0, "status": "OPEN", "created_at": "2026-11-09T08:00:00", "is_duplicate": false, "duplicate_of": null}
# exit code: 0

$ uv run python -m src.adapters.inbound.cli summary
{"total_active": 0, "breached_count": 0, "incidents": []}
# exit code: 0

$ uv run python -m src.adapters.inbound.cli health
{"status": "ok", "database": "connected"}
# exit code: 0

$ DATABASE_URL="postgresql://invalid:invalid@127.0.0.1:59999/incidentops" uv run python -m src.adapters.inbound.cli health
{"status": "error", "database": "unavailable"}
# exit code: 1

$ docker compose -f docker-compose.yml config
name: starter-project
services:
  api:
    environment:
      DATABASE_URL: postgresql://incidentops:incidentops@db:5432/incidentops
    networks:
      default: null
    build:
      context: /mnt/c/Users/pabli/github/starter-project
      dockerfile: Dockerfile
    depends_on:
      db:
        condition: service_healthy
        required: true
    healthcheck:
      test:
        - CMD
        - python
        - -c
        - import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health',
          timeout=3)
      timeout: 5s
      interval: 10s
      retries: 5
    ports:
      - mode: ingress
        target: 8000
        published: "8000"
        protocol: tcp
  db:
    environment:
      POSTGRES_DB: incidentops
      POSTGRES_PASSWORD: incidentops
      POSTGRES_USER: incidentops
    image: postgres:16-alpine
    networks:
      default: null
    volumes:
      - type: volume
        source: postgres_data
        target: /var/lib/postgresql/data
        volume: {}
    healthcheck:
      test:
        - CMD-SHELL
        - pg_isready -U incidentops -d incidentops
      timeout: 3s
      interval: 5s
      retries: 5
networks:
  default:
    name: starter-project_default
volumes:
  postgres_data:
    name: starter-project_postgres_data
# exit code: 0
```
