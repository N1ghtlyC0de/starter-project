<!-- Sync Impact Report
- Version change: (unfilled template / none) → 1.0.0
- Modified principles: none (initial ratification; no prior constitution version)
- Added sections: Core Principles (I–V), Sección 2 — Dominio: Contratos y Reglas de Negocio,
  Sección 3 — Calidad y Flujo de Trabajo, Governance
- Removed sections: none
- Follow-up TODOs: none
-->

# IncidentOps Constitution

## Core Principles

### I. Núcleo Determinista Único
Todo el motor de reglas de negocio reside única y exclusivamente en `src/domain/`
(`models.py`, `triage_rules.py`, `sla_calculator.py`) y no se duplica en capas externas
(API REST, CLI, casos de uso ni adaptadores de salida).
- `src/domain/` es puro: no importa frameworks web, clientes de base de datos ni
  librerías de infraestructura.
- Vocabularios cerrados: severidades `P0`–`P3`; componentes y equipos válidos
  (`Backend-Core`, `Platform-SRE`, `Data-DBA`, `Security-IAM`); estados de incidente
  `OPEN`, `IN_PROGRESS`, `ESCALATION_REQUIRED`, `RESOLVED`.
- `sla_calculator.py` es determinista y puro: sin `datetime.now()`; el reloj se congela
  con `resolved_at or reference_time`.
- Clave de duplicados: `<componente>:<categoría>` en minúsculas y kebab-case.
- Clasificación por impacto real, nunca por palabras de prisa ("hoy", "urgente" son
  trampas léxicas); sin coincidencia → `P3`, `reporting-api`, `Platform-SRE`, con
  rationale explícito.

Rationale: un único núcleo evita reglas divergentes entre REST, CLI y futuros
adaptadores (MCP), y hace que triaje y SLA sean probables sin levantar infraestructura.

### II. Arquitectura Hexagonal Estricta (ADR-003)
Las dependencias apuntan siempre hacia adentro: adaptadores → aplicación → dominio,
nunca al revés. El estado actual y el estado objetivo (ADR-003) se distinguen abajo.

Estado actual:
- `src/domain/` es puro: no importa frameworks web, clientes de base de datos ni
  librerías de infraestructura.
- `src/application/` expone los casos de uso compartidos
  (`IncidentService.triage_incident`, `ValidationError`) en `services.py`.
- `src/adapters/inbound/` contiene los adaptadores de entrada: API REST (FastAPI +
  Pydantic v2) y CLI (Typer).

Estado objetivo (ADR-003):
- `src/application/` define los puertos secundarios tipados con `typing.Protocol`
  (ubicación planificada: `ports.py`).
- `src/adapters/outbound/` contendrá los adaptadores de salida (persistencia)
  intercambiables, configurados vía `DATABASE_URL` como mecanismo planificado;
  SQLite3 de la biblioteca estándar por defecto, sin ORMs pesados.
- Preparado para un futuro adaptador MCP sin duplicar lógica de dominio.

Rationale: separar el núcleo de los mecanismos de entrada y salida permite añadir
interfaces (MCP) o cambiar el motor de base de datos sin tocar las reglas de triaje y SLA.

### III. Gobernanza Técnica y Pila Tecnológica
La pila tecnológica y sus herramientas son fijas salvo decisión documentada mediante ADR.
- Gestión de dependencias y entorno con `uv`; Python >= 3.10.
- FastAPI + Pydantic v2 para la API REST; Typer para la CLI.
- SQLite3 de la biblioteca estándar como motor de persistencia por defecto, sin ORMs
  pesados, hasta que un ADR específico lo sustituya.
- Estilo de código: usar `Optional[...]`, nunca `X | None` (compatibilidad con
  versiones < 3.10).

Rationale: una pila acotada reduce la superficie de cambio y evita que la elección de
un ORM o framework acople el dominio.

### IV. Verificación Estática de Fronteras Hexagonales
Cuando un linter esté configurado, la frontera hexagonal se verifica estáticamente en
cada cambio. `uv run ruff check src/` debe pasar sin errores en `src/` como compuerta
de calidad; cualquier importación prohibida que cruce la frontera del dominio rompe
el build. No se fusiona código con fallos de lint pendientes.

Rationale: la verificación automatizada evita que el acoplamiento entre capas se
introduzca de forma silenciosa.

### V. Pruebas BDD Obligatorias
El comportamiento de aceptación se especifica y verifica con pruebas BDD automatizadas.
- Especificaciones BDD (`Given / When / Then`) en `specs/` y pruebas de aceptación con
  `pytest`; `uv run pytest -v` es la verificación principal y debe pasar en verde.
- Cada principio y regla de dominio tiene cubrimiento de prueba; no se acepta código
  sin pruebas de aceptación asociadas.
- Cualquier decisión arquitectónica estructural y difícil de revertir requiere un ADR
  (plantilla MADR) antes de implementar.

Rationale: BDD hace los requisitos ejecutables y el ADR documenta decisiones
irreversibles.

## Sección 2 — Dominio: Contratos y Reglas de Negocio

- Política de SLA: `P0` (60 min) y `P1` (240 min) en calendario continuo 24/7;
  `P2` (480 min) y `P3` (1440 min) solo horario hábil (L–V 08:00–18:00, 600 min/día).
- `_calculate_business_minutes(start, end)`: iteración diaria O(D), acumula segundos y
  trunca una sola vez al final; `end_time = resolved_at or reference_time`.
- Escalamiento preventivo: `requires_escalation =
  status != "RESOLVED" and resolved_at is None and elapsed >= 75 %` del SLA; persiste
  tras el incumplimiento.
- Validación de entradas vacías/solo espacios vive solo en `IncidentService`
  (`src/application/services.py`): la API la mapea a `422` y la CLI a código de salida
  `1`; no se duplica en los adaptadores.
- Contratos públicos intactos: no reescribir tipos de dominio ni las firmas de
  `evaluate_sla_status`, `get_sla_rule_for_severity` o `classify_incident_report`.

## Sección 3 — Calidad y Flujo de Trabajo

- Pruebas de aceptación BDD obligatorias en `tests/` con `pytest`; verificación
  principal `uv run pytest -v`.
- Verificación estática previa a merge: `uv run ruff check src/` (cuando un linter
  esté configurado).
- Gestión de dependencias y releases con `uv`; etiquetas semánticas para versiones.
- Revisión de cambios: todo pull request verifica el cumplimiento de esta Constitución
  (dominio puro, fronteras hexagonales, pruebas en verde).

## Governance

Esta Constitución prevalece sobre cualquier otra práctica del repositorio
(`AGENTS.md`, ADRs, scripts) en caso de conflicto.
- Enmienda: cualquier cambio requiere documentación del motivo, aprobación del equipo
  de arquitectura y un plan de migración si afecta contratos públicos; cada enmienda se
  registra con nueva versión y fecha de modificación.
- Versionado: semántico (MAJOR.MINOR.PATCH). MAJOR por eliminaciones o redefiniciones
  retroincompatibles de principios; MINOR por nuevos principios o expansiones
  materiales de guía; PATCH por aclaraciones y correcciones de redacción sin impacto
  semántico.
- Revisión de cumplimiento: se audita en cada ciclo que `src/domain/` no tenga imports
  externos, que `uv run ruff check src/` pase (cuando un linter esté configurado) y
  que `uv run pytest -v` esté en verde.
- Datos de gobernanza ausentes se registran como `TODO(<CAMPO>)` hasta su resolución.

**Version**: 1.0.0 | **Ratified**: 2026-11-24 | **Last Amended**: 2026-11-24
