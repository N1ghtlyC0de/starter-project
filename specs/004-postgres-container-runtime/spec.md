# Feature Specification: Persistencia PostgreSQL, salud operativa y runtime en contenedores

**Feature Branch**: `004-postgres-container-runtime`

**Created**: 2026-12-01

**Status**: Draft

**Input**: User description: "Habilitar persistencia relacional dedicada en PostgreSQL intercambiable con SQLite vía DATABASE_URL, exponer verificación real de salud operativa por HTTP y CLI, y proveer un runtime reproducible en dos contenedores (api y db) con Docker Compose."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Verificar salud operativa del sistema (Priority: P1)

Un operador o sistema de monitoreo necesita consultar el estado de salud operativa de IncidentOps para confirmar que el servicio responde y tiene conectividad real con el almacenamiento de datos, tanto desde HTTP como desde la terminal.

**Why this priority**: Permite detectar fallos de conectividad en tiempo real y habilita los chequeos automáticos de contenedores y orquestadores.

**Independent Test**: Consultar la salud del servicio con un almacenamiento operativo y luego simular indisponibilidad del almacenamiento, verificando los códigos y cuerpos JSON en HTTP y CLI sin depender de Docker.

**Acceptance Scenarios**:

1. **Given** que el almacenamiento de incidentes responde correctamente, **When** se consulta la salud operativa por HTTP (`GET /health`) o por terminal (subcomando `health`), **Then** el servicio responde con éxito (HTTP 200 / código de salida 0) y el cuerpo JSON `{"status": "ok", "database": "connected"}`.
2. **Given** que el almacenamiento de incidentes no está disponible o falla la comprobación de conectividad, **When** se consulta la salud operativa por HTTP (`GET /health`) o por terminal (subcomando `health`), **Then** HTTP responde 503 con `{"status": "error", "database": "unavailable"}` y la terminal imprime ese mismo JSON en la salida estándar con código de salida 1.

---

### User Story 2 - Seleccionar motor de persistencia por configuración (Priority: P1)

Un operador necesita alternar entre almacenamiento embebido (SQLite) para desarrollo/pruebas y base de datos relacional dedicada (PostgreSQL) mediante una única variable de configuración (`DATABASE_URL`), sin cambiar reglas de negocio ni contratos de entrada.

**Why this priority**: Cumple el objetivo central de portabilidad y desacoplamiento de persistencia del hito H004.

**Independent Test**: Instanciar la persistencia a través del selector de configuración con URLs de SQLite y PostgreSQL y verificar que ambos cumplen el mismo contrato de almacenamiento y que una URL no soportada se rechaza explícitamente.

**Acceptance Scenarios**:

3. **Given** una configuración `DATABASE_URL` ausente/vacía (valor por defecto SQLite en memoria), apuntando a SQLite (`sqlite:///...`) o apuntando a PostgreSQL (`postgresql://...` o `postgres://...`), **When** el sistema inicializa su almacenamiento, **Then** selecciona el motor correspondiente manteniendo idéntico comportamiento de registro, detección de duplicados abiertos, resumen de activos, auditoría de SLA y chequeo de salud; ante un esquema no soportado rechaza la inicialización de forma explícita.

---

### User Story 3 - Ejecutar IncidentOps en contenedores reproducibles (Priority: P2)

Un miembro del equipo de operaciones necesita levantar IncidentOps y su base de datos relacional dedicada en un entorno reproducible de dos contenedores (`api` y `db`), garantizando que la aplicación espere a que la base esté lista y conserve los datos entre reinicios.

**Why this priority**: Permite despliegue y verificación repetible del servicio completo sin depender de instalaciones locales de PostgreSQL.

**Independent Test**: Validar la definición de empaquetado y la composición declarativa de los servicios `api` y `db` (imagen, volumen, variables de entorno, dependencia condicionada por salud y healthchecks) de forma reproducible.

**Acceptance Scenarios**:

4. **Given** la definición de empaquetado y orquestación de dos contenedores (`api` y `db`), **When** se valida o inicia el entorno contenerizado, **Then** el contenedor de base de datos usa `postgres:16-alpine` con persistencia en volumen nombrado, credenciales parametrizables con defaults locales y chequeo de disponibilidad, y el contenedor `api` recibe `DATABASE_URL` apuntando a `db`, inicia únicamente cuando `db` está saludable, inicializa el esquema de forma idempotente y expone su propio chequeo sobre `/health`.

## Contrato observable

- `GET /health`: responde HTTP `200` con `{"status": "ok", "database": "connected"}` cuando el almacenamiento responde, o HTTP `503` con `{"status": "error", "database": "unavailable"}` cuando no responde.
- CLI `health`: imprime en `stdout` el mismo JSON (`{"status": "ok", "database": "connected"}` con código `0`, o `{"status": "error", "database": "unavailable"}` con código `1`).
- Selección de almacenamiento: `DATABASE_URL` ausente, vacía o solo espacios usa `sqlite:///:memory:`; `sqlite:///...` selecciona SQLite; `postgresql://...` y `postgres://...` (normalizado a `postgresql://`) seleccionan PostgreSQL; cualquier otro esquema se rechaza con error explícito.
- Paridad de datos: las marcas de tiempo se persisten en formato ISO 8601 en texto en ambos motores para preservar el determinismo del cálculo de SLA y la detección de duplicados abiertos.

### Edge Cases

- Base de datos caída, desconectada o con credenciales inválidas durante `/health`: nunca propaga errores `500` ni trazas crudas; retorna `503` (HTTP) o código `1` (CLI) con `{"status": "error", "database": "unavailable"}` dentro de un timeout acotado de 3 segundos.
- `DATABASE_URL` vacía o solo espacios: cae al valor por defecto `sqlite:///:memory:`.
- `DATABASE_URL` con esquema desconocido o malformado (p. ej. `mysql://...`): falla rápido con error explícito en lugar de recurrir silenciosamente a SQLite.
- Reinicio del contenedor `api` sobre un volumen `db` ya inicializado: la inicialización de estructuras e índices es idempotente sin pérdida de datos.
- Múltiples invocaciones de registro o actualización del mismo identificador en el almacenamiento dedicado: actualización segura (`upsert`) sin duplicar registros.

## Clarifications

### Session 2026-12-01

- Q: Cuando la base de datos no está disponible, ¿qué salida JSON y código de salida debe emitir la CLI `health`, y cuál debe ser el timeout de comprobación en PostgreSQL? → A: CLI `health` imprime `{"status": "error", "database": "unavailable"}` en `stdout` y retorna código `1`; la comprobación en PostgreSQL usa timeout de conexión de 3 s y captura errores del driver devolviendo `False`.
- Q: ¿Cómo debe tratar la selección de almacenamiento una `DATABASE_URL` vacía/solo espacios y el prefijo `postgres://` además de `postgresql://`? → A: Ausente, vacía o solo espacios usa `sqlite:///:memory:`; se aceptan `sqlite:///`, `postgresql://` y `postgres://` (normalizado a `postgresql://`); cualquier otro esquema falla explícitamente con `ValueError`.
- Q: ¿Cómo deben configurarse las credenciales de PostgreSQL en Docker Compose y la inicialización del esquema ante reinicios sobre un volumen existente? → A: Variables parametrizables con defaults de desarrollo local (`${POSTGRES_USER:-incidentops}`, `${POSTGRES_PASSWORD:-incidentops}`, `${POSTGRES_DB:-incidentops}`), volumen nombrado para `db` e inicialización perezosa e idempotente del esquema e índices en la primera operación de datos (de modo que la indisponibilidad temporal de `db` permita responder `503`/código `1` en `health`).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema MUST exponer `GET /health` que ejecute una comprobación real de conectividad contra el almacenamiento activo y responda `200` con `{"status": "ok", "database": "connected"}` si responde.
- **FR-002**: El sistema MUST responder `503` con `{"status": "error", "database": "unavailable"}` en `GET /health` cuando la comprobación de conectividad retorne falso o falle, sin propagar excepciones crudas.
- **FR-003**: El sistema MUST exponer el subcomando CLI `health` que imprima el mismo JSON que `GET /health` en `stdout`, devolviendo código `0` cuando la base está conectada y código `1` cuando no está disponible.
- **FR-004**: El sistema MUST seleccionar el motor de persistencia mediante `DATABASE_URL` (ausente/vacía → `sqlite:///:memory:`; `sqlite:///` → SQLite; `postgresql://` o `postgres://` → PostgreSQL; cualquier otro esquema → error explícito).
- **FR-005**: El adaptador de PostgreSQL MUST ofrecer paridad funcional completa con SQLite (guardar/actualizar de forma idempotente, consultar por identificador, buscar duplicados abiertos excluyendo `RESOLVED` y el propio identificador, listar activos `OPEN`/`IN_PROGRESS` con filtro opcional por componente, crear esquema/índices de forma idempotente y verificar salud con timeout de 3 s).
- **FR-006**: El proyecto MUST proveer empaquetado de contenedor para el servicio de aplicación y orquestación de dos contenedores (`api` y `db` con `postgres:16-alpine`), con volumen nombrado, credenciales parametrizables con defaults locales, `DATABASE_URL` hacia `db`, arranque condicionado por salud (`db` saludable antes de `api`) y healthcheck en `/health`.

### Requisitos No Funcionales (RNF)

- **RNF-001 (Aislamiento arquitectónico)**: El núcleo de dominio, la capa de aplicación y los adaptadores inbound MUST permanecer agnósticos al motor y al driver relacional; la verificación estática de fronteras debe pasar sin errores.
- **RNF-002 (Seguridad de consultas)**: Toda consulta al almacenamiento dedicado MUST usar parámetros enlazados (sin interpolación de valores de usuario en cadenas de consulta).
- **RNF-003 (Reproducibilidad del runtime)**: La imagen del servicio MUST construirse de forma determinista con `uv` y el archivo de bloqueo sobre una base ligera Python 3.12, excluyendo artefactos locales y secretos del contexto de construcción.
- **RNF-004 (Disponibilidad y acotamiento de fallos)**: La comprobación de salud MUST completarse en tiempo acotado (`connect_timeout=3` s en PostgreSQL) y nunca filtrar trazas ni credenciales del almacenamiento.
- **RNF-005 (Pruebas deterministas sin servicios externos obligatorios)**: La suite de aceptación MUST ejecutarse de forma aislada y reproducible sin requerir un servidor PostgreSQL activo en el host de pruebas.

### Key Entities *(include if feature involves data)*

- **Estado de salud operativa**: Indicador de estado del servicio (`ok` / `error`) y estado de conectividad de la base de datos (`connected` / `unavailable`).
- **Configuración de almacenamiento**: URI de conexión (`DATABASE_URL`) que determina el motor de persistencia activo sin alterar las entidades de negocio existentes (`Incidente`, `Evaluación de SLA`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El 100 % de las verificaciones de salud en HTTP y CLI devuelven exactamente el contrato esperado tanto en estado conectado (`200` / `0`) como en estado no disponible (`503` / `1`).
- **SC-002**: El 100 % de las operaciones de almacenamiento (guardado, consulta, duplicados abiertos, activos y salud) están cubiertas con el mismo contrato para SQLite y PostgreSQL sin modificar el dominio.
- **SC-003**: La configuración de contenedores (`api` + `db`) valida sintáctica y estructuralmente con volumen persistente, `DATABASE_URL`, credenciales parametrizables y healthchecks en ambos servicios.
- **SC-004**: El 100 % de la verificación estática de fronteras y la suite de pruebas de aceptación (hitos 001–004) pasan en verde en una ejecución limpia.

## Assumptions

- Las reglas de triaje, SLA y validación de entradas de los hitos 001–003 permanecen intactas.
- El driver relacional ligero sin ORM (`psycopg[binary]`) ya fue aprobado en ADR-004 y en la Constitución v1.1.0.
- No se requiere migración automática de datos existentes desde SQLite hacia PostgreSQL ni soporte multi-tenant en este hito.
