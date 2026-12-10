# Feature Specification: Triaje agéntico con respaldo determinista

**Feature Branch**: `005-langgraph-triage-agent`

**Created**: 2026-12-10

**Status**: Draft

**Input**: User description: "Cuando llega un reporte de incidente (triaje o
registro completo), el sistema entiende el problema real aunque no haya palabras
clave literales, consulta incidentes pasados similares como contexto y nunca deja
de responder aunque el servicio de IA falle."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Triaje agéntico de un reporte parafraseado (Priority: P1)

Un operador reporta una caída en lenguaje natural, sin los términos literales que
esperaban las reglas heurísticas. El sistema debe comprender el impacto real y
clasificarlo correctamente.

**Why this priority**: Es el valor central de la feature; corrige los falsos
negativos de severidad del motor literal.

**Independent Test**: Enviar un reporte sin "502"/"urgente" (p. ej. caída total de
facturación en el checkout) al clasificador agéntico con un LLM determinista de
prueba y verificar la clasificación y la estrategia.

**Acceptance Scenarios**:

1. **Given** un reporte parafraseado de una caída total de facturación en el
   checkout, sin las palabras "502" ni "urgente", **When** se solicita el triaje
   con el agente LangGraph (LLM determinista de prueba), **Then** el resultado es
   `severity=P0`, `component=payments-gateway`, `recommended_team=Backend-Core` y
   `strategy="langgraph_agent"`.

---

### User Story 2 - Enriquecimiento con incidentes históricos similares (Priority: P1)

El agente consulta la memoria semántica para usar incidentes pasados parecidos
como contexto de la clasificación.

**Why this priority**: El contexto histórico mejora la calidad del triaje y hace
trazable qué incidentes previos informaron la decisión.

**Independent Test**: Indexar incidentes históricos en un almacén semántico en
memoria, ejecutar el triaje agéntico y verificar que sus IDs aparecen en
`similar_incident_ids` de forma coherente con la clasificación.

**Acceptance Scenarios**:

2. **Given** incidentes históricos similares indexados en la memoria semántica,
   **When** el agente clasifica un nuevo reporte, **Then** el nodo de recuperación
   devuelve sus identificadores en `similar_incident_ids` (máximo 3), coherentes
   con la clasificación emitida.

---

### User Story 3 - Fallback determinista automático ante fallo del modelo (Priority: P1)

Si el servicio de IA no está disponible (sin `GEMINI_API_KEY`, error o timeout del
proveedor, o salida inválida), el sistema degrada en silencio al motor
determinista sin dejar de responder.

**Why this priority**: Garantiza la disponibilidad operativa del triaje offline y
sin cuota de LLM, exigida por ADR-005 y la Constitución.

**Independent Test**: Invocar el agente sin clave o con un LLM que lanza
excepción y verificar que devuelve un resultado válido con
`strategy="heuristic_fallback"`.

**Acceptance Scenarios**:

3. **Given** que falta `GEMINI_API_KEY` o que el modelo lanza un error/timeout o
   produce una salida fuera de los literales válidos, **When** se solicita el
   triaje, **Then** el sistema degrada automáticamente a
   `RuleBasedTriageClassifier`, devuelve un resultado válido (severidad,
   componente y equipo del vocabulario cerrado) y `strategy="heuristic_fallback"`.

---

### User Story 4 - Rechazo de entradas vacías o inválidas (Priority: P2)

Las entradas vacías o solo con espacios se rechazan antes de invocar el agente o
la memoria semántica.

**Why this priority**: Preserva el contrato de validación existente y evita
invocaciones inútiles al LLM o al almacén vectorial.

**Independent Test**: Enviar `incident_id`/`raw_text` vacío por API, CLI y MCP y
verificar el error controlado sin que se invoque el agente ni el almacén.

**Acceptance Scenarios**:

4. **Given** un `incident_id` o `raw_text` vacío o solo con espacios, **When** se
   solicita el triaje, **Then** el sistema lo rechaza antes de invocar el agente o
   la memoria semántica: `422` en la API, código de salida `1` en la CLI y error
   controlado en MCP.

---

### User Story 5 - Paridad multi-adaptador (Priority: P2)

REST, CLI y MCP exponen el mismo comportamiento de clasificación porque comparten
`IncidentService`.

**Why this priority**: La consistencia entre canales evita divergencias de
clasificación y de contrato de salida.

**Independent Test**: Ejecutar triaje y registro por los tres adaptadores con el
mismo clasificador inyectado y verificar que todos exponen `strategy` y
`similar_incident_ids`.

**Acceptance Scenarios**:

5. **Given** el mismo clasificador de triaje inyectado, **When** se ejecutan
   `triage_incident` y `create_incident` por REST, CLI y MCP, **Then** los tres
   pasan por el mismo `IncidentService` y exponen `strategy` (nombrado
   `triage_strategy` en la respuesta de registro) y `similar_incident_ids`.

## Contrato de clasificación

- El triaje y el registro aceptan `incident_id`/`raw_text` (y `title` en el
  registro) no vacíos ni solo con espacios; la validación vive solo en
  `IncidentService`.
- El clasificador se expresa como `TriageClassifierPort` (`@runtime_checkable`
  `Protocol`) con `classify(incident_id: str, raw_text: str) -> TriageResult`.
- `TriageResult` conserva sus campos previos y añade `strategy: str` (por defecto
  `"heuristic"`) y `similar_incident_ids: tuple[str, ...]` (por defecto vacío),
  manteniendo compatibilidad con Semana 1 y 2.
- El agente usa `strategy="langgraph_agent"` cuando clasifica con el LLM y
  `strategy="heuristic_fallback"` cuando degrada al motor determinista.
- `similar_incident_ids` contiene como máximo 3 identificadores.
- La salida de triaje expone `strategy` y `similar_incident_ids`; la respuesta de
  registro expone `triage_strategy` y `similar_incident_ids`.

## Edge Cases

- Sin `GEMINI_API_KEY`: la fábrica inyecta `RuleBasedTriageClassifier`; el triaje
  responde con `strategy="heuristic_fallback"` (o `"heuristic"` según el modo).
- Memoria semántica vacía o que falla al recuperar: el agente continúa la
  clasificación sin abortar; `similar_incident_ids` queda vacío.
- Salida del LLM fuera de los literales válidos (`SeverityLevel`/`TeamName`): se
  descarta y se degrada al fallback determinista.
- Entradas vacías o solo con espacios: rechazo controlado antes de invocar agente
  o almacén.

## Clarifications

### Session 2026-12-10

- Q: ¿Dónde reside el clasificador con IA respecto del núcleo hexagonal? → A: En
  `src/adapters/outbound/` implementando `TriageClassifierPort`; el dominio sigue
  puro y es la línea base/fallback (ADR-005).
- Q: ¿Qué dispara el fallback determinista? → A: Falta de `GEMINI_API_KEY`,
  error/timeout del proveedor o salida fuera de los literales válidos; la
  degradación es automática y silenciosa.
- Q: ¿Qué alcance tiene esta entrega? → A: Código offline + gobernanza + pruebas
  offline; la verificación viva Docker/Gemini y el registro de ejecución en vivo
  quedan fuera de alcance (paso aparte con clave real).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST clasificar reportes con un agente LangGraph que
  comprenda el impacto real aunque falten palabras clave literales.
- **FR-002**: El agente MUST consultar incidentes similares en la memoria
  semántica (`IncidentSemanticSearchPort.search_similar`, `only_open=False`,
  `limit=3`, `min_similarity=0.45`) y exponer sus IDs en `similar_incident_ids`.
- **FR-003**: El sistema MUST degradar automáticamente a `RuleBasedTriageClassifier`
  ante ausencia de clave, error/timeout del proveedor o salida inválida,
  devolviendo un resultado válido con `strategy="heuristic_fallback"`.
- **FR-004**: El clasificador MUST exponerse tras `TriageClassifierPort` en la
  capa de aplicación; `src/domain/` y `src/application/` MUST NOT importar
  LangGraph, LangChain, clientes LLM ni el SDK de MCP.
- **FR-005**: `IncidentService.triage_incident` y `IncidentService.create_incident`
  MUST usar el clasificador inyectado; cuando no hay clasificador, delegan en
  `classify_incident_report`.
- **FR-006**: REST, CLI y MCP (`triage_incident` y `create_incident`) MUST exponer
  `strategy` (nombrado `triage_strategy` en la respuesta de registro) y
  `similar_incident_ids`.
- **FR-007**: El sistema MUST rechazar `incident_id`/`raw_text`/`title` vacíos o
  solo con espacios antes de invocar al agente o la memoria semántica (`422` API,
  salida `1` CLI, error controlado MCP).
- **FR-008**: Las pruebas automatizadas de la feature MUST ejecutarse 100 %
  offline (sin red, Docker ni LLM real), con dobles en memoria.

### Key Entities *(include if feature involves data)*

- **TriageResult**: Resultado de clasificación; añade `strategy` y
  `similar_incident_ids` a los campos existentes.
- **TriageClassifierPort**: Puerto secundario de clasificación de triaje.
- **Incidente similar**: Coincidencia semántica usada como contexto; aporta su ID
  a `similar_incident_ids`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Un reporte parafraseado de caída total de facturación se clasifica
  como P0/payments-gateway/Backend-Core con `strategy="langgraph_agent"`.
- **SC-002**: Ante fallo del modelo o ausencia de clave, el 100 % de las
  solicitudes de triaje devuelven un resultado válido con
  `strategy="heuristic_fallback"`.
- **SC-003**: REST, CLI y MCP exponen `strategy`/`triage_strategy` y
  `similar_incident_ids` de forma consistente para un mismo clasificador.
- **SC-004**: `uv run ruff check src/` pasa con 0 imports de
  LangGraph/LangChain/MCP en `src/domain/` o `src/application/`.

## Assumptions

- La memoria semántica (ADR-004) ya existe y se reutiliza como contexto; su
  ausencia no impide clasificar.
- El clasificador se cablea en `factory.create_incident_service()` según la
  presencia de `GEMINI_API_KEY`.
- Los contratos públicos de triaje y SLA permanecen intactos; `TriageResult`
  conserva sus defaults para compatibilidad hacia atrás.
