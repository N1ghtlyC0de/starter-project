# Roadmap — IncidentOps

| Hito | Enfoque | Qué habilita (producto / operaciones) |
|---|---|---|
| H001 — Triaje multi-interfaz | Clasificación y enrutamiento determinista de reportes | Consumo inmediato sin persistencia, desde web y terminal |
| H002 — Resumen de incidentes activos | Consulta de incidentes activos, incumplimientos de SLA y filtro por componente | Visibilidad operativa desde web y terminal |
| H003 — Ciclo de vida, duplicados y SLA | Registro persistente de incidentes, detección de duplicados abiertos, auditoría de SLA | Trazabilidad y control de SLA en cualquier instante de referencia |
| H004 — Persistencia relacional dedicada y runtime en contenedores | Base de datos relacional dedicada y ejecución contenedor reproducible | Ejecución reproducible con chequeo real de conectividad operativa |
| H005 — Triaje agéntico con respaldo determinista | Reemplaza las reglas literales de severidad/componente/equipo/clave de correlación por un agente de IA que usa el historial de incidentes similares como referencia y conserva el motor determinista como fallback automático en REST, CLI y MCP | Triaje que comprende reportes parafraseados sin perder disponibilidad offline ni ante falta de cuota del LLM |
