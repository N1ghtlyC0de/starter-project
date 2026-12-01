# Feature Specification: Consulta de resumen de incidentes activos

**Feature Branch**: `002-active-incidents-summary`

**Created**: 2026-11-24

**Status**: Draft

**Input**: User description: "Necesitamos consultar el resumen de incidentes actualmente activos (OPEN e IN_PROGRESS) tanto por API HTTP como por CLI, indicando el total activo, cuántos incumplieron su SLA y el detalle de cada incidente (título, componente, severidad, estado, minutos transcurridos y si requiere escalamiento), permitiendo filtrar opcionalmente por componente."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Consultar resumen de incidentes activos por API HTTP (Priority: P1)

Un usuario del equipo de operaciones necesita consultar, mediante una llamada HTTP, el resumen de incidentes activos para conocer cuántos hay, cuántos incumplieron su SLA y el detalle de cada uno, sin necesidad de usar la terminal.

**Why this priority**: Es el canal principal de consulta para operaciones y monitoreo; entrega el valor central de la funcionalidad.

**Independent Test**: Puede probarse de forma independiente realizando una petición HTTP al endpoint y verificando el cuerpo de la respuesta (totales y detalle), sin depender de la CLI.

**Acceptance Scenarios**:

1. **Given** que existen incidentes en estados OPEN e IN_PROGRESS en el sistema, **When** se consulta el resumen de incidentes activos por API HTTP, **Then** la respuesta incluye el total de incidentes activos (excluyendo RESOLVED), la cantidad que incumplió su SLA y el detalle de cada incidente (título, componente, severidad, estado, minutos transcurridos y si requiere escalamiento).

2. **Given** que se pasa un filtro por componente, **When** se consulta el resumen por API HTTP, **Then** solo se incluyen incidentes de ese componente en el total y el detalle.

---

### User Story 2 - Consultar resumen de incidentes activos por CLI (subcomando `summary`) (Priority: P2)

Un usuario de la terminal necesita obtener el mismo resumen de incidentes activos desde la línea de comandos, para usarlo en scripts o verificaciones rápidas.

**Why this priority**: Proporciona el mismo valor que la API por terminal, útil para operaciones y automatización ligera; debe ser consistente con la API.

**Independent Test**: Puede probarse de forma independiente ejecutando el comando CLI y verificando la salida estándar y el código de salida, sin depender de la API HTTP.

**Acceptance Scenarios**:

3. **Given** que no hay incidentes activos, o que el filtro por componente no coincide con ninguno, **When** se consulta el resumen por CLI (subcomando `summary`), **Then** la consulta es exitosa, informa total activo cero, cero incumplimientos de SLA y detalle vacío, y el código de salida es 0.

4. **Given** el mismo estado de incidentes activos, **When** se consulta el resumen por CLI (subcomando `summary`), **Then** el total activo, la cantidad de incumplimientos de SLA y el detalle de cada incidente coinciden con los devueltos por la API HTTP.

## Contrato de consulta

- Ambos canales (API HTTP y CLI subcomando `summary`) aceptan un filtro opcional por componente.
- Un parámetro opcional `reference_time` permite evaluaciones deterministas; por defecto se usa el instante actual.
- El filtro por componente vacío o solo con espacios se trata como si no hubiera filtro.
- Solo se consideran incidentes activos: estados OPEN e IN_PROGRESS; RESOLVED queda excluido.
- La respuesta correcta (HTTP 200 y salida JSON de la CLI) es un objeto con `total_active` (entero), `breached_count` (entero) e `incidents` (lista de detalle).
- Cada elemento de `incidents` contiene `title`, `component`, `severity`, `status`, `elapsed_minutes` y `requires_escalation`.
- Cuando no hay incidentes activos o el filtro no coincide, la respuesta es exitosa con `total_active=0`, `breached_count=0` e `incidents=[]`.

## Edge Cases

- Componente inexistente o sin incidentes activos: resultado vacío (total activo 0, cero incumplimientos, detalle vacío).
- Incidente exactamente en el límite del SLA: no se considera incumplido, porque `is_breached` requiere superar estrictamente los minutos permitidos. Un incidente abierto sin marca de resolución que alcanza el 75 % del SLA sí requiere escalamiento (`requires_escalation`), aunque no esté incumplido.

## Clarifications

### Session 2026-11-24

- Q: ¿Cuando se proporciona un filtro de componente vacío o solo con espacios, el sistema debe devolver todos los incidentes activos (tratándolo como si no hubiera filtro) o no devolver ningún incidente? → A: Devolver todos los incidentes activos (filtro vacío = sin filtro)

### Session 2026-12-01

- Q: ¿Qué ocurre cuando el filtro por componente apunta a un componente inexistente o sin incidentes activos? → A: Resultado vacío: total activo 0, cero incumplimientos de SLA y detalle vacío; la consulta es exitosa.
- Q: ¿Un incidente activo exactamente en el umbral de incumplimiento de SLA (o de escalamiento al 75 %) se cuenta como incumplido? → A: No: `is_breached` exige superar estrictamente el SLA permitido. Al 75 % se activa `requires_escalation` si el incidente está abierto y no tiene marca de resolución; son reglas distintas del dominio.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST permitir consultar el resumen de incidentes activos (OPEN e IN_PROGRESS) mediante API HTTP.
- **FR-002**: El sistema MUST permitir consultar el mismo resumen mediante CLI (subcomando `summary`).
- **FR-003**: El resumen MUST incluir el total de incidentes activos.
- **FR-004**: El resumen MUST incluir la cantidad de incidentes activos que incumplieron su SLA.
- **FR-005**: El resumen MUST incluir el detalle de cada incidente activo: título, componente, severidad, estado, minutos transcurridos y si requiere escalamiento.
- **FR-006**: El sistema MUST permitir filtrar opcionalmente los incidentes activos por componente, aplicando el filtro tanto al total como al detalle.
- **FR-007**: Los resultados de la API HTTP y del CLI MUST ser coherentes (mismos totales y detalle) para un mismo estado de incidentes.
- **FR-008**: La determinación de incumplimiento de SLA y de requerimiento de escalamiento MUST basarse en las reglas del dominio (P0/P1 24/7, P2/P3 horario hábil, escalamiento al 75 %).

### Key Entities *(include if feature involves data)*

- **Incidente activo**: Incidente en estado OPEN o IN_PROGRESS; atributos clave: título, componente, severidad, estado, minutos transcurridos, incumplimiento de SLA, requiere escalamiento.
- **Componente**: Área o servicio al que pertenece un incidente (vocabulario cerrado de componentes); usado como filtro opcional.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de las consultas devuelven el mismo total activo, incumplimientos de SLA y detalle por API HTTP y por CLI.
- **SC-002**: El filtro por componente reduce el total y el detalle solo a incidentes de ese componente, sin omitir ninguno válido.
- **SC-003**: Cuando no hay incidentes activos, o el filtro no coincide con ninguno, el resumen informa total cero y cero incumplimientos de SLA, con detalle vacío.

## Assumptions

- Los incidentes y sus datos de estado, severidad, componente y tiempo ya están registrados en el sistema; esta característica solo los consulta, no los crea ni modifica.
- Los minutos transcurridos, el incumplimiento de SLA y la necesidad de escalamiento se calculan con las reglas deterministas del dominio de SLA, con un tiempo de referencia opcional que por defecto es el instante actual.
- El filtro por componente usa los valores exactos del vocabulario de componentes del dominio.
- La consulta es de solo lectura y no persiste datos.
