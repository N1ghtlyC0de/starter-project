# Constitución del Proyecto — IncidentOps

## 1. Dominio determinista único
Existe un único motor de reglas de negocio y no se duplica en capas externas:
- Severidades `P0`–`P3`; `P0`/`P1` operan 24/7 y `P2`/`P3` en horario hábil (L–V 08:00–18:00).
- Escalamiento preventivo al 75 % del SLA; persiste tras el incumplimiento.
- Equipos válidos: `Backend-Core`, `Platform-SRE`, `Data-DBA`, `Security-IAM`.
- Estados de incidente: `OPEN`, `IN_PROGRESS`, `ESCALATION_REQUIRED`, `RESOLVED`.
- Clave de duplicados: `<componente>:<categoría>` (minúsculas, kebab-case).
Estas reglas residen únicamente en el núcleo de dominio.

## 2. Arquitectura Hexagonal (ADR-003)
- Núcleo puro en `src/domain/` sin dependencias de frameworks ni de motor de BD.
- Puertos secundarios con `typing.Protocol` y casos de uso compartidos en `src/application/` (orquestados por `IncidentService`).
- Adaptadores primarios en `src/adapters/inbound/`: API REST y CLI; el núcleo queda preparado para un futuro adaptador MCP sin duplicar lógica.
- Adaptadores secundarios intercambiables en `src/adapters/outbound/`: SQLite por defecto; cualquier cambio de motor de BD requiere su propio ADR previo.

## 3. Gobernanza técnica y calidad
- Python >=3.10 gestionado con `uv`.
- FastAPI + Pydantic v2 para REST; Typer para CLI.
- SQLite3 de la biblioteca estándar, sin ORMs pesados.
- Especificación BDD (`Given / When / Then`) y pruebas de aceptación automatizadas con `pytest`.
- Cualquier decisión arquitectónica estructural y difícil de revertir requiere un ADR (plantilla MADR) antes de implementar.
