# Feature Specification: Evaluación sistemática del Agente de Triaje (Graders & Evals)

**Feature Branch**: `006-triage-agent-evals`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "Queremos evaluar cuantitativamente el desempeño del
Agente de Triaje (`LangGraphTriageAgent`) frente al motor determinista por reglas
(`RuleBasedTriageClassifier`) sobre los incidentes representativos del sistema,
midiendo exactitud de severidad, exactitud de equipo, cumplimiento del
contrato/estrategia y calidad de la justificación técnica con un juez LLM en
nuestro servidor local de MLflow."

## Clarifications

### Session 2026-12-10

- **Plataforma**: MLflow 3 autohospedado (`ghcr.io/mlflow/mlflow:v3.18.0`) bajo el
  perfil `eval`; experimento `incidentops-triage-evals`.
- **Aislamiento**: toda evaluación corre contra `db-eval` (:5433,
  `incidentops_eval`), nunca contra la base operativa `db` (:5432). Una guarda en
  `resolve_eval_database_url()` exige esquema PostgreSQL, nombre terminado en
  `_eval` y distinto de `DATABASE_URL`.
- **Golden dataset**: `evals/datasets/triage_golden.json` con exactamente 10 casos
  (`TRIAGE-01`…`TRIAGE-10`) reutilizando ejemplos de Semanas 1–3 más un caso de
  borde nuevo, con cobertura de las cuatro severidades `P0`–`P3`.
- **Scorers deterministas**: `severity_exact_match`, `team_exact_match` y
  `domain_contract_and_strategy` devuelven `Feedback` con `value` en
  `{"yes","no"}`. `domain_contract_and_strategy` valida que `severity` y
  `recommended_team` pertenezcan a los literales del dominio y que
  `strategy == expected_agent_strategy` (`"langgraph_agent"`), detectando
  degradaciones silenciosas a `"heuristic_fallback"`.
- **LLM-as-a-Judge**: `build_triage_rationale_judge(judge_model=None)` usa
  `make_judge(name="triage_rationale_quality", …, model="gemini:/<modelo>",`
  `feedback_value_type=Literal["yes","no"], generate_rationale_first=True)` con
  `GEMINI_JUDGE_MODEL` (por defecto `gemini-2.5-flash`). Las instrucciones usan
  solo variables reservadas de MLflow (`{{ inputs }}`, `{{ outputs }}`,
  `{{ expectations }}`).
- **Runner**: `evals/run_triage_eval.py` ejecuta dos corridas nombradas
  (`triage_rules_baseline` con `RuleBasedTriageClassifier(strategy="heuristic_baseline")`
  y `triage_langgraph_agent` con `LangGraphTriageAgent`), soporta `--skip-judge` y
  **no modifica ningún archivo dentro de `src/`**.
- **Backward-compat**: toda la suite de Semanas 2–3 y la de dedup de la Práctica
  Guiada de Semana 4 siguen pasando sin cambios.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Golden dataset estructuralmente válido (Priority: P1)

El equipo necesita un conjunto de referencia balanceado antes de medir nada.

**Why this priority**: Sin verdad de referencia válida ninguna métrica es confiable.

**Independent Test**: Cargar `triage_golden.json` y validar número de casos,
unicidad de IDs, cobertura de severidades y pertenencia a literales del dominio.

**Acceptance Scenarios**:

1. **Given** el archivo `evals/datasets/triage_golden.json`, **When** se valida su
   estructura, **Then** contiene exactamente 10 casos con IDs únicos
   `TRIAGE-01`…`TRIAGE-10`, cubre las cuatro severidades `P0`–`P3` y cada
   `expectations.recommended_team` pertenece a los cuatro equipos válidos.

---

### User Story 2 - Scorers deterministas de severidad y equipo (Priority: P1)

**Why this priority**: Son la medida barata, rápida y 100 % reproducible del acierto.

**Independent Test**: Invocar los scorers con salidas correctas e incorrectas.

**Acceptance Scenarios**:

1. **Given** una salida con `severity` igual a la esperada, **When** se ejecuta
   `severity_exact_match`, **Then** devuelve `Feedback(value="yes")`; con severidad
   distinta devuelve `Feedback(value="no")`.
2. **Given** una salida con `recommended_team` distinto al esperado, **When** se
   ejecuta `team_exact_match`, **Then** devuelve `Feedback(value="no")`.

---

### User Story 3 - Contrato de dominio y detección de degradación (Priority: P1)

**Why this priority**: Un acierto final puede ocultar una degradación de costo
(caída silenciosa a `heuristic_fallback`) o una violación de los literales.

**Independent Test**: Ejecutar `domain_contract_and_strategy` sobre una salida con
`strategy="heuristic_fallback"` y sobre una con severidad fuera de `P0`–`P3`.

**Acceptance Scenarios**:

1. **Given** una salida cuyo `strategy` es `"heuristic_fallback"` cuando se esperaba
   `"langgraph_agent"`, **When** se ejecuta `domain_contract_and_strategy`, **Then**
   devuelve `Feedback(value="no")`.
2. **Given** una salida con `severity` fuera de los literales del dominio, **When**
   se ejecuta `domain_contract_and_strategy`, **Then** devuelve `Feedback(value="no")`.

---

### User Story 4 - Construcción offline del juez de justificación (Priority: P2)

**Why this priority**: El juez debe poder construirse y probarse sin red ni cuota.

**Independent Test**: Construir el juez con `judge_model="gemini-2.5-flash"` y
verificar su URI de modelo sin realizar llamadas de red.

**Acceptance Scenarios**:

1. **Given** `GEMINI_JUDGE_MODEL` o el argumento `judge_model`, **When** se llama
   `build_triage_rationale_judge(judge_model="gemini-2.5-flash")`, **Then** se
   construye un juez con modelo `"gemini:/gemini-2.5-flash"`,
   `generate_rationale_first=True` y `feedback_value_type` sobre `{"yes","no"}`, sin
   ninguna llamada de red.

---

### User Story 5 - Comparación de dos corridas nombradas en MLflow (Priority: P1)

**Why this priority**: Es el entregable central: baseline vs. agente lado a lado.

**Independent Test**: Verificar que el runner define dos corridas nombradas y que el
formateador de reporte las presenta sin tocar `src/`.

**Acceptance Scenarios**:

1. **Given** el runner `evals/run_triage_eval.py` conectado a `MLFLOW_TRACKING_URI`
   y al entorno aislado `db-eval`, **When** se ejecuta la evaluación comparativa,
   **Then** registra dos corridas nombradas `triage_rules_baseline` y
   `triage_langgraph_agent` en el experimento `incidentops-triage-evals` sin
   modificar ningún archivo dentro de `src/`, y el reporte Markdown compara sus
   métricas `*/mean`.

## Requirements *(mandatory)*

- **FR-001**: La suite vive íntegramente en `evals/` y `tests/`; no modifica `src/`.
- **FR-002**: `resolve_eval_database_url()` rechaza con `ValueError` cualquier URL
  vacía, no-PostgreSQL, de base no terminada en `_eval`, o igual a `DATABASE_URL`.
- **FR-003**: El golden dataset tiene 10 casos válidos con cobertura `P0`–`P3`.
- **FR-004**: Los tres scorers deterministas devuelven `Feedback` con `"yes"`/`"no"`.
- **FR-005**: El juez se construye offline con proveedor `gemini:/` y
  `generate_rationale_first=True`.
- **FR-006**: El runner ejecuta dos corridas nombradas y admite `--skip-judge`.
- **FR-007**: Todas las pruebas heredadas (Semanas 2–3 + dedup de Semana 4) siguen
  en verde; `uv run ruff check src/ evals/ tests/` reporta `All checks passed!`.

## Success Criteria *(mandatory)*

- **SC-001**: `uv run pytest -v` pasa al 100 %, incluidas
  `tests/test_week4_triage_evals.py` y las heredadas.
- **SC-002**: `uv run ruff check src/ evals/ tests/` → `All checks passed!`, con
  `mlflow` bloqueado en `src/domain/`, `src/application/` y `src/adapters/inbound/`.
- **SC-003**: En MLflow UI el experimento `incidentops-triage-evals` muestra las dos
  corridas con sus cuatro métricas (`severity_exact_match/mean`,
  `team_exact_match/mean`, `domain_contract_and_strategy/mean`,
  `triage_rationale_quality/mean`).
