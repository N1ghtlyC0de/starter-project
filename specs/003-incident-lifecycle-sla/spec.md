# Feature Specification: Ciclo de vida, duplicados y auditoría de SLA

**Feature Branch**: `003-incident-lifecycle-sla`

**Created**: 2026-12-01

**Status**: Draft

**Input**: User description: "Registrar incidentes de forma persistente detectando duplicados abiertos y auditar su SLA en cualquier instante de referencia, tanto por API HTTP como por CLI."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Registrar un incidente (Priority: P1)

El equipo de operaciones necesita registrar un reporte y recibir de inmediato su clasificación y si corresponde a un incidente ya abierto, para evitar trabajo duplicado sin perder el registro.

**Why this priority**: Habilita la trazabilidad de los incidentes y es la base de la auditoría posterior.

**Independent Test**: Registrar un reporte nuevo y verificar la respuesta 201 con su clasificación y sin duplicado, sin depender de la auditoría ni de la CLI.

**Acceptance Scenarios**:

1. **Given** que no hay incidentes abiertos con la misma clave de duplicados, **When** se registra un reporte con título y texto, **Then** la respuesta es 201 con la clasificación (severidad, componente, equipo recomendado y clave de duplicados), `is_duplicate=false` y `duplicate_of=null`.
2. **Given** que existe un incidente abierto con la misma clave de duplicados y otro incidente resuelto con esa misma clave, **When** se registra un reporte nuevo con esa clave, **Then** la respuesta es 201 con estado `OPEN`, `is_duplicate=true` y `duplicate_of` identificando al incidente abierto más antiguo (desempate por identificador), sin considerar los resueltos.

---

### User Story 2 - Auditar el SLA de un incidente (Priority: P1)

Un operador necesita consultar el SLA de un incidente ya registrado en un instante de referencia determinado, para verificar incumplimientos y escalamientos sin depender del reloj del sistema.

**Why this priority**: Entrega la trazabilidad y el control de SLA en cualquier instante, resultado central del hito.

**Independent Test**: Registrar un incidente P2 un viernes por la tarde y consultar su SLA el lunes por la mañana con un instante de referencia explícito; verificar los minutos y las banderas, sin depender de la CLI.

**Acceptance Scenarios**:

3. **Given** un incidente P2 registrado el viernes 2026-11-06 a las 17:00 y consultado el lunes 2026-11-09 a las 09:00, **When** se solicita su auditoría de SLA, **Then** el resultado informa 120 minutos transcurridos, 480 minutos permitidos, 360 minutos restantes, `is_breached=false` y `requires_escalation=false`.
4. **Given** un identificador de incidente inexistente o un instante de referencia anterior al registro, **When** se solicita la auditoría, **Then** se responde 404 en el primer caso y 422 en el segundo, sin devolver una evaluación.

---

### User Story 3 - Registrar y auditar desde la terminal (Priority: P2)

Un usuario de la terminal necesita registrar y auditar incidentes con los mismos resultados que la API, para usarlo en scripts y verificaciones rápidas.

**Why this priority**: Garantiza la paridad de interfaces exigida por la arquitectura del proyecto.

**Independent Test**: Ejecutar los comandos `create` y `sla` sobre un mismo estado de incidentes y comparar su JSON y códigos de salida con los de la API, sin depender de flujos HTTP.

**Acceptance Scenarios**:

5. **Given** el mismo estado de incidentes, **When** se registran y auditan desde la terminal con los comandos `create` y `sla`, **Then** la salida JSON y los códigos de salida coinciden con los de la API, y un registro con campos vacíos devuelve el código 1.

## Contrato de registro y auditoría

- `POST /api/v1/incidents`: `title` y `raw_text` obligatorios (vacíos o solo espacios → 422); `incident_id` opcional, autogenerado `INC-<HEX8>` cuando se omite; un `incident_id` proporcionado que ya exista se rechaza con 409 Conflicto, sin sobrescribir; `created_at` opcional; `status` por defecto `OPEN`; 201 con la clasificación, `is_duplicate` y `duplicate_of` (`null` cuando no hay duplicado).
- Duplicado abierto: misma clave de duplicados en estados `OPEN`, `IN_PROGRESS` o `ESCALATION_REQUIRED`; se excluyen `RESOLVED` y el propio incidente.
- `GET /api/v1/incidents/{incident_id}/sla`: `reference_time` opcional; 404 si el identificador no existe; 422 si `reference_time` es anterior a `created_at`; las marcas con zona se convierten a UTC sin zona y las marcas sin zona se interpretan como UTC antes de comparar.
- CLI: `create --title ... --raw-text ... [--incident-id ...] [--created-at ...]` y `sla --incident-id ... [--reference-time ...]`; campos vacíos → código 1; salida JSON equivalente a la API.
- Evaluación determinista: P0/P1 24/7; P2/P3 en horario hábil L–V 08:00–18:00; el límite exacto no incumple; escalamiento preventivo al 75 %.

### Edge Cases

- Reporte con título o texto vacío o solo espacios: no se registra (422 en API, código 1 en CLI).
- Clave de duplicados compartida solo con incidentes resueltos: no se marca como duplicado.
- Instante de referencia anterior al registro: 422, evaluado tras normalizar ambas marcas a UTC sin zona.
- Marcas de tiempo con zona horaria frente a marcas sin zona: las aware se convierten a UTC sin zona y las naive se interpretan como UTC.
- Identificador proporcionado que ya existe: 409 Conflicto, sin sobrescribir el registro previo.

## Clarifications

### Session 2026-12-01

- Q: ¿Qué estado debe tener un incidente detectado como duplicado abierto y a cuál de varios duplicados abiertos debe apuntar `duplicate_of`? → A: Se persiste con estado `OPEN`; `duplicate_of` apunta al incidente abierto más antiguo por `created_at` (desempate por identificador); los resueltos se ignoran.
- Q: ¿Cómo se comparan `created_at` y `reference_time` cuando uno tiene zona horaria y el otro no? → A: Las marcas aware se convierten a UTC y se vuelven naive; las naive se interpretan como UTC; la comparación ocurre siempre entre marcas naive.
- Q: ¿Qué debe ocurrir si el `incident_id` proporcionado al registrar ya existe? → A: Se rechaza con 409 Conflicto y no se sobrescribe el registro previo.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST registrar incidentes mediante `POST /api/v1/incidents` y responder 201 con la clasificación, `is_duplicate` y `duplicate_of`.
- **FR-002**: El sistema MUST ofrecer el mismo registro mediante el comando CLI `create`, con salida JSON y código de salida 0.
- **FR-003**: El sistema MUST rechazar títulos o textos vacíos o solo espacios con 422 en API y código 1 en CLI, sin registrar el incidente.
- **FR-004**: El sistema MUST generar un `incident_id` con formato `INC-<HEX8>` cuando se omita, aceptar `created_at` opcional, usar `OPEN` como estado por defecto y rechazar con 409 un `incident_id` proporcionado que ya exista.
- **FR-005**: El sistema MUST detectar duplicados abiertos por clave de duplicados en `OPEN`, `IN_PROGRESS` y `ESCALATION_REQUIRED`, excluyendo `RESOLVED` y el propio incidente, y devolver el 201 con `is_duplicate=true` y `duplicate_of` apuntando al más antiguo por `created_at` (desempate por identificador).
- **FR-006**: El sistema MUST permitir auditar el SLA mediante `GET /api/v1/incidents/{incident_id}/sla` y mediante el comando CLI `sla`, con `reference_time` opcional.
- **FR-007**: El sistema MUST responder 404 cuando el identificador no exista y 422 cuando `reference_time` sea anterior a `created_at`, tras normalizar las marcas aware a UTC naive y tratar las naive como UTC.
- **FR-008**: El sistema MUST aplicar las reglas de SLA del dominio: P0/P1 24/7, P2/P3 en horario hábil, límite exacto sin incumplimiento y escalamiento al 75 %.
- **FR-009**: Los resultados de la API y del CLI MUST coincidir para el mismo registro y la misma auditoría.

### Key Entities *(include if feature involves data)*

- **Incidente registrado**: identificador, título, texto del reporte, clasificación (severidad, componente, equipo recomendado, clave de duplicados), estado, fecha de registro y fecha de resolución.
- **Auditoría de SLA**: minutos transcurridos, permitidos y restantes, indicador de incumplimiento e indicador de escalamiento.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de los registros nuevos devuelven 201 con la clasificación completa y sin duplicado.
- **SC-002**: El 100 % de los duplicados abiertos se identifican sin confundirlos con incidentes resueltos.
- **SC-003**: La auditoría del caso P2 viernes 17:00 → lunes 09:00 devuelve 120/480/360 minutos con `is_breached=false` y `requires_escalation=false`.
- **SC-004**: El 100 % de las operaciones de registro y auditoría producen el mismo resultado por API y por CLI.

## Assumptions

- La clasificación se obtiene del motor de triaje ya existente; el registro no modifica las reglas de negocio.
- El identificador autogenerado usa ocho caracteres hexadecimales en mayúsculas.
- El registro es persistente y el estado por defecto es `OPEN`.
- Se emplean los vocabularios cerrados de severidades, equipos y estados de la Constitución.
