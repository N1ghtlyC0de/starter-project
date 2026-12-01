# ADR-001: Persistencia de Incidentes con SQLite de la Biblioteca Estándar (sin ORM)

- **Estado**: Aceptado (reemplazado parcialmente por ADR-004)
- **Fecha**: 2026-11-24
- **Autor(es)**: Equipo de Arquitectura & SRE — IncidentOps
- **Reemplaza a**: Ninguno
- **Reemplazado parcialmente por**: ADR-004

---

## 1. Contexto y Problema

Este ADR formaliza de forma retroactiva una decisión ya vigente desde la Semana 1: el repositorio de persistencia de IncidentOps utiliza `sqlite3` de la biblioteca estándar de Python, sin ORMs ni dependencias externas. El proyecto carecía hasta ahora de un ADR que documentara esta decisión estructural y difícil de revertir. La Constitución y ADR-003 establecen que el motor de persistencia es intercambiable tras un puerto y que cambiarlo requiere su propio ADR.

---

## 2. Opciones Consideradas

1. **Opción A — `sqlite3` de la biblioteca estándar (sin ORM)**:
   - *Ventajas*: Cero dependencias externas; compatible con Python >= 3.10 sin instalar paquetes adicionales; determinista y sencillo de auditar; suficiente para el volumen actual de datos y para el repositorio en memoria usado en pruebas de rendimiento; desacopla el dominio de cualquier tecnología de mapeo objeto-relacional.
   - *Desventajas*: Requiere mapeo manual entre filas de SQL y objetos de dominio; no dispone de capa automática de migraciones de esquema ni de lazy-loading.

2. **Opción B — ORM como SQLAlchemy**:
   - *Ventajas*: Portabilidad teórica hacia otros motores relacionales; migraciones automatizadas; mapeo objeto-relacional que reduce el código de acceso a datos.
   - *Desventajas*: Añade el costo de una dependencia externa pesada y de configuración/mapeo adicional frente a un esquema pequeño y estable, sin aportar valor al alcance actual.

---

## 3. Decisión Arquitectónica

Se aprueba la **Opción A**: `sqlite3` de la biblioteca estándar, sin ORM, como motor de persistencia por defecto. La elección se justifica por méritos técnicos: cero dependencias externas, determinismo y facilidad de auditoría, suficiencia para el volumen actual de datos, y el hecho de que el motor queda aislado en el adaptador secundario tras un puerto definido en la capa de aplicación, lo que lo hace intercambiable. La Constitución y ADR-003 son consistentes con esta decisión.

---

## 4. Consecuencias y Trade-offs

- **Positivas**: Cero dependencias externas; dominio puro sin acoplamiento a tecnologías de mapeo objeto-relacional; persistencia intercambiable vía puerto de aplicación; alineamiento con la Constitución y ADR-003.
- **Negativas / Trade-offs**: Código de mapeo manual objeto-fila; ausencia de migraciones automáticas de esquema; cualquier evolución hacia otro motor de base de datos requerirá un nuevo ADR previo.
