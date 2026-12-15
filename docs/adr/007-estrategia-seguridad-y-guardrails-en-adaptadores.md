# ADR-007: Estrategia de seguridad y guardrails en adaptadores

- **Estado**: Aceptado
- **Fecha**: 2026-12-15
- **Autor(es)**: Equipo IncidentOps (ISIA)
- **Reemplaza a**: *(ninguno)*

---

## 1. Contexto y Problema

El modelado de amenazas (STRIDE + OWASP Top 10 / OWASP LLM) de IncidentOps identificó
cuatro vectores críticos (V1–V4) que comparten una misma raíz arquitectónica: **datos
externos no confiables cruzan hacia los agentes LLM y las fronteras de protocolo sin
delimitación, saneamiento ni mínimo privilegio**.

- V1/V2 (OWASP LLM01 — *Prompt Injection* directo e *Indirect RAG Poisoning*):
  `LangGraphTriageAgent` y `LangGraphDuplicateDetector` interpolan `raw_text`, títulos
  y candidatos recuperados de `pgvector` directamente en el *prompt*, permitiendo que
  una directiva maliciosa degrade un P0 a P3 o fuerce un falso duplicado.
- V3 (OWASP LLM06 — *Excessive Agency* / Confused Deputy): el servidor MCP expone
  escritura sin modo mínimo privilegio y devuelve texto externo sin etiquetar.
- V4 (OWASP API Security): la API HTTP carece de autenticación opcional, límites de
  entrada y manejo de errores sin fuga; el contenedor corre como `root`.

La decisión estructural y difícil de revertir es **dónde vive la lógica de seguridad
de agentes** (saneamiento de *prompts*, delimitación de contenido no confiable, pisos
de seguridad y controles de mínimo privilegio). Esta decisión condiciona la pureza del
dominio (Constitución, Principio I y II / ADR-003) y la portabilidad entre interfaces
(REST, CLI, MCP, evals). Cambiarla después implicaría reescribir fronteras y mover
reglas entre capas, con alto costo.

Restricciones vigentes: `src/domain/` y `src/application/` deben permanecer 100 % puros
(Ruff `TID251` ya prohíbe LLM/MLflow/SDK MCP ahí); los agentes viven en
`src/adapters/outbound/` y los adaptadores primarios (API/MCP) en
`src/adapters/inbound/`.

---

## 2. Opciones Consideradas

1. **Opción A — Guardrails como componente de adaptadores (defensa en profundidad en
   `src/adapters/`)**:
   El saneamiento, la delimitación XML y los pisos de seguridad se implementan en un
   módulo de adaptadores secundarios (`src/adapters/outbound/agent_guardrails.py`) que
   usan los agentes; los controles de frontera (mínimo privilegio MCP, autenticación y
   límites HTTP) viven en los adaptadores primarios.
   - *Ventajas*: mantiene `src/domain/` puro; reutilizable por todos los agentes y
     fronteras; determinista y testeable 100 % offline; alineado con la arquitectura
     hexagonal existente; coste operativo nulo (sin servicios externos).
   - *Desventajas*: la cobertura de patrones de inyección es propia (no delega en un
     modelo entrenado); exige disciplina para no duplicar lógica entre adaptadores.
2. **Opción B — Proxy/modelo guardia externo (p. ej. Llama Guard u otro clasificador
   de seguridad gestionado)**:
   Un servicio externo inspecciona entradas/salidas de los agentes antes/después del
   modelo principal.
   - *Ventajas*: detección basada en modelo potencialmente más amplia; descarga la
     lógica de detección del repositorio.
   - *Desventajas*: añade una dependencia de red/infraestructura y latencia; introduce
     cuota/costo y una nueva superficie de fallo; dificulta las pruebas offline y la
     reproducibilidad en CI; no resuelve por sí solo el mínimo privilegio MCP ni los
     controles HTTP (V3/V4).
3. **Opción C — Validaciones de *prompts* acopladas dentro de `src/domain/`**:
   Incorporar el saneamiento y los pisos de seguridad al núcleo de reglas.
   - *Ventajas*: un único lugar central para las reglas.
   - *Desventajas*: viola ADR-003 y la Constitución (el dominio dejaría de ser agnóstico
     de LLM y protocolos); rompe `TID251`; acopla el núcleo a detalles de *prompting* y
     MCP que no le corresponden.

---

## 3. Decisión Arquitectónica

Se elige la **Opción A**: la estrategia de seguridad y *guardrails* de agentes se
implementa como **defensa en profundidad dentro de los adaptadores**, nunca en el
dominio. Concretamente:

- `src/adapters/outbound/agent_guardrails.py` concentra el saneamiento de texto, la
  delimitación XML de contenido externo (`<untrusted_*>`) y los pisos de seguridad
  deterministas (dedup y triaje); lo consumen `LangGraphDuplicateDetector` y
  `LangGraphTriageAgent`.
- Los controles de frontera viven en los adaptadores primarios: mínimo privilegio en
  `src/adapters/inbound/mcp_server.py` (`INCIDENTOPS_MCP_READONLY`, etiquetado de datos
  externos) y autenticación/límites/errores en `src/adapters/inbound/api/`.
- La observabilidad (trazas MLflow opt-in) también vive en `src/adapters/outbound/`
  (decidida operativamente sobre ADR-006, sin crear un ADR nuevo para MLflow).

Se rechaza la Opción B por el costo operativo, la dependencia de red y la pérdida de
reproducibilidad offline, y la Opción C por violar la pureza del dominio.

```mermaid
graph TD
    subgraph inbound["src/adapters/inbound (frontera primaria)"]
        API["api/ — X-API-Key, límites, 500 genérico"]
        MCP["mcp_server.py — mínimo privilegio + etiquetado"]
    end
    subgraph outbound["src/adapters/outbound (frontera secundaria)"]
        GR["agent_guardrails.py — saneamiento, XML, piso de seguridad"]
        OBS["observability.py — trazas MLflow opt-in"]
        AG["LangGraph agents (triaje / dedup)"]
    end
    DOM["src/domain — 100% puro, sin LLM ni protocolos"]
    API --> APP["src/application"]
    MCP --> APP
    AG --> GR
    AG --> OBS
    APP --> DOM
    AG -.->|puertos| APP
```

---

## 4. Consecuencias y Trade-offs

- **Positivas**: `src/domain/` permanece 100 % puro y agnóstico (Constitución I/II,
  ADR-003); los guardrails son reutilizables, deterministas y verificables sin red,
  Docker ni LLM real, lo que habilita un Quality Gate reproducible en CI; defensa en
  profundidad (frontera + piso post-modelo) que no confía solo en instrucciones del
  *prompt*; mínimo privilegio por defecto.
- **Negativas / Trade-offs**: la detección de inyección se basa en patrones propios
  mantenidos en el repositorio (no en un modelo guardia), lo que exige ampliarlos ante
  nuevas técnicas; la lógica de seguridad queda repartida entre adaptadores primarios y
  secundarios, obligando a documentar claramente su ubicación; incorporar en el futuro
  un modelo guardia externo (Opción B) requeriría un nuevo ADR que lo sitúe como
  adaptador adicional sin romper esta frontera.
