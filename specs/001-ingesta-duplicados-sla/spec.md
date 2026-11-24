# Especificación de Funcionalidad: Ingesta, Detección de Duplicados y Consulta de SLA

**Rama de funcionalidad**: `001-ingesta-duplicados-sla`
**Creado**: 2026-11-24
**Estado**: Borrador
**Entrada**: *"Necesitamos guardar los incidentes cuando llegan, avisar si ya había otro equivalente abierto, y consultar cómo va su SLA, tanto por API como desde la herramienta CLI. Usa la skill bdd-acceptance para los escenarios."*

> Nota: la skill `bdd-acceptance` no está instalada en este entorno, por lo que los escenarios se redactan siguiendo su convención habitual: **Given / When / Then (Gherkin)** con ejemplos concretos del dominio de IncidentOps.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Ingestar y persistir un incidente entrante (Priority: P1)

Como operador de IncidentOps, quiero registrar cada reporte que llega con su clasificación ya calculada, para que el equipo de guardia tenga un registro completo y determinista desde el primer momento.

**Acceptance Scenarios (BDD)**

1. **Guardar un reporte nuevo con triaje automático**
   - **Given** un reporte entrante con `id=INC-2001`, `reporter=alertas@corp.com`, `created_at=2026-11-24T10:00:00` y texto *"URGENTE: El gateway de pagos devuelve HTTP 502 en todas las transacciones"*
   - **When** se envía el reporte a la ingestión (API o CLI)
   - **Then** se persiste un `Incident` con `incident_id=INC-2001`, `severity=P0`, `component=payments-gateway`, `status=OPEN` y `created_at=2026-11-24T10:00:00`
   - **And** el resultado de la ingestión expone `recommended_team=Backend-Core`, `duplicate_group_key=payments-gateway:http-502` y el `rationale` producido por el motor de triaje
   - **And** el sistema confirma la escritura con un identificador de incidente y un estado de éxito

2. **Persistencia antes de cualquier aviso**
   - **Given** un reporte entrante válido y una base de datos SQLite accesible
   - **When** la ingestión detecta que existe un equivalente abierto
   - **Then** el incidente nuevo **igualmente queda persistido**
   - **And** la respuesta incluye el aviso de equivalencia como información adicional, nunca como rechazo de la escritura

3. **Rechazo de un identificador ya existente**
   - **Given** que ya existe el incidente `INC-1001` en la base de datos
   - **When** se intenta ingresar otro reporte con `id=INC-1001`
   - **Then** no se modifica el registro existente
   - **And** se devuelve un error de conflicto con el código `409` en API (o código de salida `3` en CLI) que identifica el `incident_id` duplicado

4. **Rechazo de un payload inválido**
   - **Given** un reporte sin `id`, sin `raw_text` o con `created_at` con formato inválido
   - **When** se envía a la ingestión
   - **Then** no se escribe nada en la base de datos
   - **And** se devuelve un error de validación (`422` en API / código de salida `2` en CLI) que indica qué campo falló

---

### User Story 2 — Avisar si ya había otro equivalente abierto (Priority: P1)

Como operador, quiero que se me avise cuando un reporte entrante describe el mismo problema que otro incidente aún abierto, para evitar duplicar esfuerzos de respuesta y poder correlacionarlos.

**Acceptance Scenarios (BDD)**

5. **Aviso por equivalente abierto con la misma clave de duplicado**
   - **Given** que `INC-1001` está persistido con `duplicate_group_key=payments-gateway:http-502` y `status=OPEN`
   - **When** llega `INC-1006` (*"Otra vez cayó la pasarela de cobros con tarjeta, error 502 al pagar"*) y se clasifica con la misma clave
   - **Then** `INC-1006` se guarda normalmente
   - **And** la respuesta incluye `duplicate_warning=true` y una lista con `INC-1001`, su `status`, su `component` y su `created_at`

6. **Sin aviso cuando el equivalente está resuelto**
   - **Given** que `INC-1001` está persistido con la clave `payments-gateway:http-502` pero con `status=RESOLVED`
   - **When** llega un nuevo reporte con esa misma clave
   - **Then** el nuevo incidente se guarda con `duplicate_warning=false`
   - **And** la lista de equivalentes está vacía

7. **Sin aviso cuando las redacciones son distintas pero el significado también**
   - **Given** que `INC-1003` está abierto con clave `reporting-api:slow-large-dataset`
   - **When** llega `INC-1009` (*"La exportación mensual a Excel se queda pensando 20 segundos pero descarga"*) y se clasifica como `reporting-api:slow-export`
   - **Then** no se emite aviso de duplicado entre ambos
   - **And** se respeta la precedencia de reglas del motor de triaje (exportación vs. gran volumen)

8. **Sin aviso cuando la clave de duplicado está vacía**
   - **Given** un reporte que no coincide con ninguna regla de triaje y cuya `duplicate_group_key` es una cadena vacía
   - **When** se ingresa y existen otros incidentes abiertos con clave vacía
   - **Then** `duplicate_warning=false`, porque una clave vacía no prueba equivalencia

9. **Aviso múltiple y estado de escalamiento**
   - **Given** dos incidentes abiertos con la misma clave, uno en `OPEN` y otro en `ESCALATION_REQUIRED`
   - **When** llega un tercer reporte equivalente
   - **Then** la respuesta lista ambos incidentes, incluido el que requiere escalamiento, porque ambos se consideran "abiertos"
   - **And** se conserva el orden de los equivalentes por `created_at` ascendente para que el resultado sea determinista

---

### User Story 3 — Consultar el estado de SLA por API (Priority: P2)

Como responsable de guardia, quiero consultar por HTTP cómo va el SLA de un incidente, para decidir si escalar antes de que venza.

**Acceptance Scenarios (BDD)**

10. **Consulta de SLA de un incidente abierto P0**
    - **Given** que `INC-1001` está persistido con `severity=P0`, `created_at=2026-11-24T10:00:00`, `status=OPEN` y sin `resolved_at`
    - **When** se solicita `GET /incidents/INC-1001/sla?reference_time=2026-11-24T10:45:00`
    - **Then** la API responde `200` con `elapsed_minutes=45`, `allowed_minutes=60`, `remaining_minutes=15`, `is_breached=false` y `requires_escalation=true` (45 ≥ 75 % de 60)
    - **And** la respuesta incluye `incident_id` y `severity` para poder correlacionarla con el aviso de duplicado

11. **Consulta de SLA en horario hábil (P2) fuera de horario**
    - **Given** un incidente `P2` creado el viernes 2026-11-20 a las 18:30 y sin `resolved_at`
    - **When** se consulta su SLA con `reference_time=2026-11-23T08:30:00` (lunes siguiente)
    - **Then** la respuesta reporta `elapsed_minutes=30` y `remaining_minutes=450`
    - **And** no contabiliza ni el viernes posterior a las 18:00 ni el fin de semana

12. **Incidente vencido pero abierto**
    - **Given** un incidente `P2` creado el lunes 2026-11-23 a las 08:00 y evaluado a las 17:00 del mismo día
    - **When** se consulta su SLA
    - **Then** `elapsed_minutes=540`, `remaining_minutes=-60`, `is_breached=true` y `requires_escalation=true`
    - **And** el hecho de haber vencido **no** desactiva la señal de escalamiento

13. **Incidente con marca de cierre**
    - **Given** un incidente con `resolved_at=2026-11-23T17:00:00` y `status=RESOLVED`
    - **When** se consulta su SLA con un `reference_time` posterior
    - **Then** el reloj se congela en `resolved_at` y `requires_escalation=false`
    - **And** `is_breached` refleja si se venció antes del cierre, no el tiempo posterior al cierre

14. **Errores de la API de SLA**
    - **Given** un `incident_id` inexistente, o un `reference_time` con formato inválido, o un `reference_time` anterior a `created_at`
    - **When** se realiza la consulta
    - **Then** la API responde `404`, `400` y `400` respectivamente
    - **And** el cuerpo del error describe la causa sin exponer trazas internas

---

### User Story 4 — Consultar el estado de SLA desde la CLI (Priority: P2)

Como ingeniero que trabaja desde terminal, quiero consultar el SLA con el mismo resultado que la API, para integrarlo en scripts y revisiones rápidas sin levantar un servidor.

**Acceptance Scenarios (BDD)**

15. **Consulta por CLI en formato legible**
    - **Given** el mismo incidente y `reference_time` del escenario 10
    - **When** ejecuto `python -m src.incidentops_cli sla INC-1001 --reference-time 2026-11-24T10:45:00`
    - **Then** la salida muestra `incident_id`, `severity`, `elapsed_minutes`, `allowed_minutes`, `remaining_minutes`, `is_breached` y `requires_escalation`
    - **And** el comando termina con código de salida `0`

16. **Consulta por CLI en formato JSON para scripts**
    - **Given** el mismo incidente y `reference_time` del escenario 10
    - **When** ejecuto el mismo comando con `--format json`
    - **Then** la salida es un único objeto JSON válido, sin texto decorativo
    - **And** sus campos y valores son idénticos a los del cuerpo de la respuesta `200` de la API para esa misma consulta

17. **Paridad API/CLI en la ingestión**
    - **Given** un reporte entrante nuevo y una base de datos vacía
    - **When** lo ingreso una vez por API y el mismo reporte (con distinto `incident_id`) por CLI
    - **Then** ambos flujos producen la misma clasificación, el mismo `duplicate_group_key` y el mismo esquema de aviso
    - **And** ambos comparten el mismo servicio de aplicación, sin lógica de negocio duplicada en los adaptadores

18. **Errores y opciones de la CLI**
    - **Given** un `incident_id` inexistente o una opción inválida
    - **When** ejecuto el comando `sla`
    - **Then** el mensaje de error se escribe en `stderr` y el código de salida es distinto de `0`
    - **And** `--help` documenta `ingest`, `sla`, `--db`, `--reference-time` y `--format`

---

### Edge Cases

- Un `reference_time` anterior a `created_at` debe rechazarse antes de calcular cualquier duración.
- Un `resolved_at` desincronizado de un `status` no resuelto no debe generar un falso escalamiento.
- Reportes con acentos, mayúsculas o variantes de género/número deben normalizarse para producir la misma clave de duplicado.
- Dos ingestiones concurrentes con la misma clave: ambas se persisten y cada una debe informar de los equivalentes ya confirmados en la base de datos en el momento de su consulta.
- Un incidente `P3` sin coincidencia de reglas tiene clave vacía y no debe agruparse con otros incidentes por defecto.
- Consultas sobre una base de datos con 10 000 registros no deben recorrer toda la tabla: la búsqueda por `incident_id` y por clave de duplicado debe usar índices.
- Un `severity` inválido almacenado en la base de datos debe producir un error controlado, no una excepción sin manejar.

---

## Requirements *(mandatory)*

### Functional Requirements

**Ingesta y persistencia**
- **FR-001**: El sistema debe persistir todo reporte válido que llega, con `incident_id`, `title`, `component`, `severity`, `status=OPEN`, `created_at` y `resolved_at=None`, usando el repositorio SQLite existente (`IncidentRepository`).
- **FR-002**: Antes de persistir, el sistema debe invocar `classify_incident_report(incident_id, raw_text)` y derivar de forma determinista `severity`, `component`, `recommended_team`, `duplicate_group_key` y `rationale`.
- **FR-003**: La operación de ingestión debe ser atómica: o se guarda el incidente completo junto con su triaje, o no se guarda nada. La detección de duplicados nunca debe impedir el guardado.
- **FR-004**: Un `incident_id` ya existente debe rechazarse con conflicto (`409` / código de salida `3`) sin sobrescribir el registro original.
- **FR-005**: Los campos obligatorios (`incident_id`, `raw_text`, `created_at`, `reporter`) y el formato ISO 8601 de `created_at` deben validarse antes de cualquier escritura, devolviendo `422` / código de salida `2`.

**Detección de equivalentes abiertos**
- **FR-006**: Tras clasificar un reporte, el sistema debe buscar incidentes ya persistidos cuya `duplicate_group_key` sea **igual, no vacía**, y cuyo `status` esté en `OPEN`, `IN_PROGRESS` o `ESCALATION_REQUIRED`.
- **FR-007**: El sistema debe excluir explícitamente de la búsqueda al propio incidente recién creado y a todo incidente con `status=RESOLVED` o `resolved_at` no nulo.
- **FR-008**: Cuando exista al menos un equivalente, la respuesta debe incluir `duplicate_warning=true` y una lista con `incident_id`, `status`, `component`, `severity` y `created_at` de cada equivalente, ordenada por `created_at` ascendente.
- **FR-009**: Cuando no existan equivalentes, la respuesta debe incluir `duplicate_warning=false` y una lista vacía. Una clave vacía nunca debe generar aviso.
- **FR-010**: La equivalencia debe depender únicamente de la clave canónica (`<component>:<symptom_category>`), no de similitud textual entre títulos, y debe respetar la precedencia de reglas de `src/triage_rules.py`.

**Consulta de SLA**
- **FR-011**: El sistema debe permitir consultar el SLA de un incidente por su `incident_id`, devolviendo todos los campos de `SLAEvaluation`: `incident_id`, `severity`, `elapsed_minutes`, `allowed_minutes`, `remaining_minutes`, `is_breached` y `requires_escalation`.
- **FR-012**: El cálculo debe delegarse sin modificaciones a `evaluate_sla_status(incident, reference_time)` de `src/sla_calculator.py`: 24/7 para `P0`/`P1`; lunes–viernes 08:00–18:00 para `P2`/`P3`; escalamiento que persiste tras el vencimiento y se desactiva con `RESOLVED` o `resolved_at`.
- **FR-013**: El parámetro `reference_time` debe ser explícito y opcional; si se omite, el adaptador inyecta la hora actual en UTC. Debe poder fijarse explícitamente para pruebas deterministas.
- **FR-014**: Un `reference_time` anterior a `created_at` debe devolver error (`400` en API, código de salida `4` en CLI) antes de calcular duraciones.

**Interfaz HTTP (API)**
- **FR-015**: La API debe exponer `POST /incidents` para la ingestión, respondiendo `201` con el incidente creado, su triaje y el aviso de duplicado.
- **FR-016**: La API debe exponer `GET /incidents/{incident_id}/sla` para la consulta de SLA, aceptando `reference_time` como parámetro de consulta y respondiendo `200` con el objeto `SLAEvaluation`.
- **FR-017**: La API debe responder `404` si el `incident_id` no existe y `400` si los parámetros son inválidos, con mensajes de error explícitos y sin trazas internas.
- **FR-018**: La API debe implementarse con la librería estándar (`http.server`, `json`), sin añadir dependencias externas al proyecto.

**Interfaz CLI**
- **FR-019**: La CLI debe exponer `python -m src.incidentops_cli ingest` (aceptando un archivo JSON o `--raw-text` con metadatos) y `python -m src.incidentops_cli sla <incident_id>`.
- **FR-020**: La CLI debe aceptar `--db` (ruta SQLite), `--reference-time` y `--format {text,json}`; el formato `json` debe emitir un único objeto JSON válido y equivalente al cuerpo de la API.
- **FR-021**: La CLI debe usar códigos de salida distintos para éxito (`0`), validación (`2`), conflicto (`3`) y tiempo inválido (`4`), escribiendo los errores en `stderr`.
- **FR-022**: La CLI y la API deben compartir un único servicio de aplicación; los adaptadores no deben duplicar reglas de triaje, deduplicación ni cálculo de SLA.

**Datos y consultas**
- **FR-023**: El esquema SQLite debe incorporar `duplicate_group_key` en la tabla `incidents` e índices sobre `incident_id` y `duplicate_group_key` para evitar escaneos completos y consultas N+1.
- **FR-024**: La persistencia y la consulta de equivalentes no deben alterar el contrato público de `Incident`, `TriageResult`, `SLAEvaluation`, `SLARule` ni de las funciones de `src/sla_calculator.py`.

### Key Entities

- **Incident**: entidad persistida; campos actuales de `src/models.py` más la clave canonical de duplicado.
- **TriageResult**: salida determinista del clasificador; aporta `severity`, `component`, `recommended_team`, `duplicate_group_key` y `rationale`.
- **DuplicateWarning**: aviso compuesto por `duplicate_warning: bool` y la lista de incidentes equivalentes abiertos.
- **SLAEvaluation**: resultado determinista de `evaluate_sla_status`; se devuelve tal cual por API y CLI.
- **SLARule / SLA_POLICY_TABLE**: política por severidad, fuente de `allowed_minutes`, cálculo 24/7 u horario hábil y umbral de escalamiento.
- **IncidentRepository**: adaptador de persistencia SQLite; se extiende con la columna de clave de duplicado y sus índices.

---

## Success Criteria *(mandatory)*

- **SC-001**: El 100 % de los reportes válidos enviados quedan persistidos con su triaje completo en un solo ciclo de ingestión.
- **SC-002**: Al ingresar en orden los 10 incidentes de `data/sample_incidents.json`, se emiten exactamente **2** avisos de duplicado: el de `INC-1006` (equivalente a `INC-1001`, clave `payments-gateway:http-502`) y el de `INC-1008` (equivalente a `INC-1003`, clave `reporting-api:slow-large-dataset`).
- **SC-003**: Cero falsos positivos en esa misma carga: `INC-1009` no se marca como duplicado de `INC-1003`/`INC-1008` y ningún incidente con clave vacía genera aviso.
- **SC-004**: Para el mismo `incident_id` y `reference_time`, la salida JSON de la CLI y el cuerpo de la API son campo a campo idénticos en el 100 % de los casos de prueba.
- **SC-005**: Los casos borde ya cubiertos por `src/sla_calculator.py` (P0/P1 24/7, viernes 18:30 → lunes 08:30, fin de semana, dos fines de semana, vencido-abierto, `resolved_at`, truncado de segundos) siguen pasando sin modificaciones en el motor.
- **SC-006**: La búsqueda por `incident_id` y por `duplicate_group_key` usa índices y no escanea la tabla completa, verificable con un plan `EXPLAIN QUERY PLAN` sobre 10 000 registros.
- **SC-007**: Con `reference_time` fijo, dos ejecuciones independientes (API y CLI) producen exactamente el mismo resultado, sin depender del reloj del sistema.

---

## Assumptions & Dependencies

- **A-001**: "API" significa una interfaz HTTP REST con cuerpos JSON, implementada con `http.server` para respetar la restricción de cero dependencias externas del repositorio.
- **A-002**: "CLI" significa el módulo ejecutable `python -m src.incidentops_cli` con `argparse`, apuntando por defecto a la misma ruta SQLite que la API.
- **A-003**: Se considera "abierto" cualquier estado distinto de `RESOLVED`: `OPEN`, `IN_PROGRESS` y `ESCALATION_REQUIRED`.
- **A-004**: La equivalencia se define por igualdad exacta de `duplicate_group_key` no vacía, ya que esa clave incluye el componente y la categoría de síntoma.
- **A-005**: El aviso es informativo; un duplicado **no** bloquea la ingestión ni funde incidentes.
- **A-006**: Se conservan los contratos públicos y la política de SLA actuales; la funcionalidad nueva se añade en capas de servicio y adaptadores.
- **A-007**: Las marcas de tiempo se manejan como `datetime` naive en UTC en los límites del sistema; la procedencia se documenta en la interfaz.

### Open Questions

- **Q-001**: ¿Se prefiere un framework HTTP (p. ej. FastAPI) en lugar de `http.server`? De ser así, debe revisarse la restricción "solo librería estándar" de `pyproject.toml`.
- **Q-002**: ¿Debe la API exponer también `GET /incidents` con filtros por componente/estado, o basta con la consulta individual de SLA?
- **Q-003**: ¿Debe persistirse el aviso de duplicado como parte del histórico del incidente (p. ej. tabla `duplicate_links`), o basta con devolverlo en la respuesta de ingestión?
- **Q-004**: ¿Se requiere autenticación/autorización en la API y en la CLI para esta iteración?
- **Q-005**: ¿Debe la CLI soportar ingestión masiva de `data/sample_incidents.json` en un solo comando además del modo por reporte?
