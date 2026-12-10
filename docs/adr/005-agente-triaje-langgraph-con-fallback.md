# ADR-005: Triaje agéntico con LangGraph tras un puerto, con fallback determinista

- **Estado**: Aceptado
- **Fecha**: 2026-12-10
- **Autor(es)**: Equipo de Arquitectura & SRE — IncidentOps
- **Reemplaza a**: Parcialmente `ADR-003` y la regla de la Constitución del
  "motor de triaje exclusivamente determinista por reglas": el motor determinista
  deja de ser el único clasificador y pasa a ser la línea base y el fallback
  detrás de un puerto de clasificación.

---

## 1. Contexto y Problema

El motor `src/domain/triage_rules.py` clasifica reportes con cadenas `if/elif`
acopladas a palabras literales. Esto produce fallos estructurales observados:

- Reportes parafraseados sin la palabra clave esperada se mal clasifican (p. ej.
  INC-3102 describe una caída total de facturación en el checkout sin mencionar
  "502" ni "urgente", y las reglas no lo elevan a P0).
- Palabras aisladas disparan severidades erróneas (cualquier mención de "hoy"
  tiende a clasificarse como P0): falsos positivos por términos sueltos.
- Vulnerabilidades expresadas en lenguaje natural (acceso tipo IDOR a datos de
  otra organización sin las frases exactas) no se detectan: falsos negativos de
  seguridad.

La necesidad opuesta es igual de estructural: el triaje debe seguir respondiendo
de forma determinista **sin conexión, sin clave de API y sin cuota de LLM**. Un
clasificador que dependa en exclusiva de un proveedor externo no puede sostener
la disponibilidad operativa que exige el servicio.

La decisión estructural es **dónde vive la clasificación con IA respecto del
núcleo hexagonal (ADR-003) y cómo se garantiza el respaldo determinista**.
Revertirla implica mover dependencias de LLM entre capas, reescribir el cableado
de los adaptadores y cambiar la frontera de pureza del dominio, por lo que
requiere ADR previo.

Restricciones vigentes (ADR-003, Constitución): `src/domain/` es puro y no
importa frameworks, clientes de BD ni librerías de IA; las dependencias apuntan
hacia adentro (adaptadores → aplicación → dominio); los puertos secundarios se
expresan con `typing.Protocol`; los contratos públicos de triaje y SLA
permanecen intactos.

---

## 2. Opciones Consideradas

1. **Opción A — Reemplazar `triage_rules.py` dentro de `src/domain/` acoplando
   `langchain-google-genai` al dominio**:
   - *Ventajas*: Un solo punto de clasificación; no hay que introducir un nuevo
     puerto ni dos implementaciones; el cambio queda concentrado en un módulo.
   - *Desventajas*: Rompe la pureza del núcleo (ADR-003): el dominio pasaría a
     importar un cliente LLM y a depender de red, clave de API y cuota; el
     dominio dejaría de ser determinista y comprobable offline; la frontera Ruff
     que prohíbe `langchain_google_genai`/`langgraph` en `src/domain/` tendría
     que relajarse; sin fallback claro, un fallo del proveedor deja al servicio
     sin triaje.

2. **Opción B — Introducir `TriageClassifierPort` en `src/application/ports.py`,
   conservar `RuleBasedTriageClassifier` (determinista) como fallback e
   implementar `LangGraphTriageAgent` en `src/adapters/outbound/` reutilizando
   `IncidentSemanticSearchPort` (elegida)**:
   - *Ventajas*: Preserva la pureza del dominio: `classify_incident_report`
     sigue siendo puro y determinista y se convierte en la línea base y el
     fallback; todo lo que sabe de LangGraph y del cliente LLM queda confinado a
     un adaptador outbound; `IncidentService` depende solo del puerto, de modo
     que REST, CLI y MCP comparten el mismo caso de uso; el agente reutiliza la
     memoria semántica (ADR-004) como contexto; el fallback determinista está
     garantizado por diseño y es 100 % comprobable offline.
   - *Desventajas*: Dos implementaciones del mismo puerto cuya equivalencia de
     contrato hay que mantener; el agente añade un grafo de estados y un prompt
     que evolucionan; la lógica de degradación (clave ausente, error del
     proveedor, salida fuera de los literales válidos) debe implementarse y
     probarse explícitamente.

---

## 3. Decisión Arquitectónica

Se adopta la **Opción B**. La clasificación de triaje se expresa como un puerto
secundario `TriageClassifierPort` en la capa de aplicación. El núcleo
determinista (`classify_incident_report`) permanece puro en `src/domain/` y se
adapta como `RuleBasedTriageClassifier`, que es a la vez la línea base y el
fallback. El `LangGraphTriageAgent` vive en `src/adapters/outbound/`: es el único
que conoce LangGraph y el cliente `ChatGoogleGenerativeAI`, recupera incidentes
similares a través de `IncidentSemanticSearchPort` (ADR-004) y, ante ausencia de
`GEMINI_API_KEY`, error/timeout del proveedor o una salida fuera de los literales
válidos (`SeverityLevel`/`TeamName`), degrada de forma automática al clasificador
determinista. `IncidentService` depende solo del puerto, por lo que el triaje y
el registro de incidentes exponen el mismo comportamiento en REST, CLI y MCP.

El diagrama muestra **capas y dirección de dependencias** (no el algoritmo
interno del agente):

```mermaid
graph TD
  subgraph Inbound["Adaptadores inbound"]
    REST["API REST"]
    CLI["CLI"]
    MCP["Servidor MCP"]
  end
  subgraph App["Aplicación"]
    SVC["IncidentService"]
    TCP["TriageClassifierPort (Protocol)"]
    SEMP["IncidentSemanticSearchPort (Protocol)"]
  end
  subgraph Domain["Dominio (puro, determinista)"]
    RULES["classify_incident_report"]
  end
  subgraph Outbound["Adaptadores outbound"]
    AGENT["LangGraphTriageAgent"]
    RBC["RuleBasedTriageClassifier"]
    PGV["PgVectorIncidentSemanticStore"]
  end

  REST --> SVC
  CLI --> SVC
  MCP --> SVC
  SVC --> TCP
  AGENT -.implementa.-> TCP
  RBC -.implementa.-> TCP
  AGENT --> SEMP
  PGV -.implementa.-> SEMP
  RBC --> RULES
  AGENT -->|fallback| RBC
```

---

## 4. Consecuencias y Trade-offs

- **Positivas**: El dominio sigue puro, determinista y comprobable sin red; la
  dependencia de LLM y de LangGraph queda aislada en un solo adaptador outbound;
  el servicio mantiene disponibilidad del triaje aun sin clave o sin cuota; REST,
  CLI y MCP comparten clasificador por construcción; el agente aprovecha la
  memoria semántica existente como contexto sin acoplarla al núcleo.
- **Negativas / Trade-offs**: Dos implementaciones del puerto cuya paridad de
  contrato hay que verificar; el agente introduce un grafo de estados, un prompt
  y una política de degradación que deben mantenerse y probarse; la salida gana
  dos campos (`strategy`, `similar_incident_ids`) que los adaptadores deben
  propagar de forma consistente.
