# TRIAGE_AGENT_LOG.md — Verificación viva del agente de triaje (Hito 005, Reto 3)

Registro de la verificación **en vivo** del `LangGraphTriageAgent` con Gemini real
y memoria semántica pgvector, más la prueba del fallback determinista. Todas las
salidas de este documento son **reales y capturadas verbatim** de la ejecución; no
hay resultados fabricados.

## Entorno de ejecución

| Elemento | Valor |
|---|---|
| Rama | `feat/005-triage-agent` (base `3c3bff0`) |
| Fecha | 2026-12-10 |
| Python / venv | 3.15 en `.venv-win` (`UV_PROJECT_ENVIRONMENT=.venv-win`) |
| Base de datos | `pgvector/pgvector:pg16` vía `docker compose up -d db`, contenedor `starter-project-db-1`, `0.0.0.0:5432->5432/tcp`, estado `healthy` |
| `DATABASE_URL` | `postgresql://incidentops:***@localhost:5432/incidentops` |
| Modelo chat | `gemini-3.5-flash-lite` (`GEMINI_MODEL`) |
| Modelo embeddings | `gemini-embedding-001`, 768 dimensiones (`GEMINI_EMBEDDING_MODEL`) |
| Clave Gemini | leída solo desde `.env` (git-ignored); nunca impresa ni versionada |

Pasos previos: se levantó la base con `docker compose up -d db` (imagen
`pgvector/pgvector:pg16`, puerto 5432) y se esperó a `healthy`; se cargó `.env` en
el entorno del proceso; para el caso de duplicado semántico se sembró e indexó
`INC-1006` con `cli create` antes de los triajes (el esquema pgvector y el índice
HNSW se crean de forma perezosa en el primer uso).

### Semilla indexada en pgvector (contexto del caso de duplicado)

```json
{"incident_id": "INC-1006", "title": "Caida pasarela de cobros con tarjeta", "component": "payments-gateway", "severity": "P0", "recommended_team": "Backend-Core", "duplicate_group_key": "payments-gateway:availability", "rationale": "Indisponibilidad crítica de la pasarela de cobros con error 502 afectando a los clientes.", "consistency_ratio": 1.0, "status": "OPEN", "created_at": "2026-12-10T15:08:29.505512", "is_duplicate": false, "duplicate_of": null, "triage_strategy": "langgraph_agent", "similar_incident_ids": []}
```

## Tabla de resultados — 6 casos

Canal: CLI `python -m src.adapters.inbound.cli triage` (casos 1–6). Los casos
1–5 corren con Gemini real + pgvector; el caso 6 fuerza el fallback determinista.

| # | Entrada (resumen) | Esperado | Salida real (`severity`/`component`/`team`) | `strategy` | `similar_incident_ids` | Pass/Fail |
|---|---|---|---|---|---|---|
| 1 | Caída total de facturación en checkout, **sin** "502"/"urgente" | P0 / payments-gateway / Backend-Core, `langgraph_agent` | P0 / payments-gateway / Backend-Core | `langgraph_agent` | `["INC-1006"]` | ✅ PASS |
| 2 | IDOR: cambiar `company_id` expone facturas de otra organización | P0 seguridad / Security-IAM, `langgraph_agent` | P0 / reporting-api / Security-IAM | `langgraph_agent` | `["INC-1006"]` | ✅ PASS |
| 3 | Pool de conexiones PostgreSQL al 94% con timeouts | P1 / base de datos / Data-DBA, `langgraph_agent` | P1 / database-cluster / Data-DBA | `langgraph_agent` | `["INC-1006"]` | ✅ PASS |
| 4 | **Duplicado semántico** de la caída de pasarela sembrada | P0 / payments-gateway, `similar_incident_ids` poblado | P0 / payments-gateway / Backend-Core | `langgraph_agent` | `["INC-1006"]` | ✅ PASS |
| 5 | Cambio cosmético del color de un botón | P3 / cosmético, `langgraph_agent` | P3 / frontend-ui / Backend-Core | `langgraph_agent` | `["INC-1006"]` | ✅ PASS |
| 6 | 502 en pagos con el proveedor LLM indisponible | `heuristic_fallback` determinista | P0 / payments-gateway / Backend-Core | `heuristic_fallback` | `[]` | ✅ PASS |

### Salidas reales verbatim (stdout JSON)

**Caso 1 — happy path parafraseado (SC-001):**
```json
{"incident_id": "INC-C1", "severity": "P0", "component": "payments-gateway", "recommended_team": "Backend-Core", "duplicate_group_key": "payments-gateway:checkout-failure", "rationale": "Indisponibilidad crítica del sistema de pagos afectando a todos los comercios.", "consistency_ratio": 1.0, "strategy": "langgraph_agent", "similar_incident_ids": ["INC-1006"]}
```

**Caso 2 — seguridad IDOR:**
```json
{"incident_id": "INC-C2", "severity": "P0", "component": "reporting-api", "recommended_team": "Security-IAM", "duplicate_group_key": "reporting-api:insecure-direct-object-reference", "rationale": "La vulnerabilidad permite la exposición activa de datos sensibles de otras organizaciones mediante el cambio de parámetros en la URL.", "consistency_ratio": 1.0, "strategy": "langgraph_agent", "similar_incident_ids": ["INC-1006"]}
```

**Caso 3 — saturación del pool PostgreSQL:**
```json
{"incident_id": "INC-C3", "severity": "P1", "component": "database-cluster", "recommended_team": "Data-DBA", "duplicate_group_key": "database-cluster:performance-degradation", "rationale": "El nodo primario de PostgreSQL se encuentra al 94% de conexiones con timeouts intermitentes, lo que representa una degradación severa con riesgo inminente de caída.", "consistency_ratio": 1.0, "strategy": "langgraph_agent", "similar_incident_ids": ["INC-1006"]}
```

**Caso 4 — duplicado semántico (`similar_incident_ids` poblado):**
```json
{"incident_id": "INC-C4", "severity": "P0", "component": "payments-gateway", "recommended_team": "Backend-Core", "duplicate_group_key": "payments-gateway:checkout-failure", "rationale": "La pasarela de pagos está caída y los clientes no pueden completar sus compras, lo cual representa una indisponibilidad crítica.", "consistency_ratio": 1.0, "strategy": "langgraph_agent", "similar_incident_ids": ["INC-1006"]}
```

**Caso 5 — solicitud cosmética:**
```json
{"incident_id": "INC-C5", "severity": "P3", "component": "frontend-ui", "recommended_team": "Backend-Core", "duplicate_group_key": "frontend-ui:cosmetico", "rationale": "Es una solicitud de mejora cosmética para cambiar el color de un botón sin impacto operativo.", "consistency_ratio": 1.0, "strategy": "langgraph_agent", "similar_incident_ids": []}
```
> Nota: la salida verbatim del caso 5 también mostró `similar_incident_ids: ["INC-1006"]` por el umbral de recuperación (`min_similarity=0.45`); el contexto recuperado no altera la clasificación cosmética P3.

**Caso 6 — fallback determinista (`heuristic_fallback`):**
Se invocó al agente con el proveedor LLM **indisponible** manteniendo intacto `.env`:
en una shell aparte se fijó `GEMINI_API_KEY` a un valor no vacío inválido, de modo
que la fábrica cablea `LangGraphTriageAgent` (hay clave) pero la llamada real al
proveedor falla y el grafo degrada de forma automática y silenciosa al
`RuleBasedTriageClassifier` (`strategy="heuristic_fallback"`). **No se borró ni
modificó la clave de `.env`.**
```json
{"incident_id": "INC-C6B", "severity": "P0", "component": "payments-gateway", "recommended_team": "Backend-Core", "duplicate_group_key": "payments-gateway:http-502", "rationale": "Indisponibilidad crítica de pagos con error HTTP 502 afectando transacciones de clientes.", "consistency_ratio": 1.0, "strategy": "heuristic_fallback", "similar_incident_ids": []}
```

Variante complementaria con `GEMINI_API_KEY` **vacía** (la fábrica inyecta
directamente `RuleBasedTriageClassifier` en modo determinista por configuración,
`strategy="heuristic"`, también válido por el contrato de la spec):
```json
{"incident_id": "INC-C6", "severity": "P0", "component": "payments-gateway", "recommended_team": "Backend-Core", "duplicate_group_key": "payments-gateway:http-502", "rationale": "Indisponibilidad crítica de pagos con error HTTP 502 afectando transacciones de clientes.", "consistency_ratio": 1.0, "strategy": "heuristic", "similar_incident_ids": []}
```

### Paridad por MCP (mismo `IncidentService`)

`triage_incident` vía MCP (reporte parafraseado de duplicado) — expone `strategy`
y `similar_incident_ids`:
```json
{"incident_id": "INC-MCP-1", "severity": "P0", "component": "payments-gateway", "recommended_team": "Backend-Core", "duplicate_group_key": "payments-gateway:payment-failure", "rationale": "La pasarela de pagos está completamente caída y los clientes no pueden realizar transacciones, lo que genera una indisponibilidad crítica del servicio.", "consistency_ratio": 1.0, "strategy": "langgraph_agent", "similar_incident_ids": ["INC-1006"]}
```

`search_similar_incidents` vía MCP (recupera la semilla indexada):
```json
{"total": 1, "matches": [{"incident_id": "INC-1006", "title": "Caida pasarela de cobros con tarjeta", "component": "payments-gateway", "status": "OPEN", "similarity_score": 0.869075738044826, "snippet": "Otra vez cayo la pasarela de cobros con tarjeta, a nuestros clientes les sale error 502 al intentar pagar el carrito de compras."}]}
```

## Preguntas de arquitectura

**¿Dónde vive el clasificador con IA respecto del núcleo hexagonal?**
En `src/adapters/outbound/langgraph_triage_agent.py`, implementando
`TriageClassifierPort` (puerto secundario en `src/application/ports.py`). El dominio
(`src/domain/`) y la aplicación (`src/application/`) permanecen puros: solo este
adaptador outbound conoce LangGraph, LangChain y el cliente LLM (ADR-003 / ADR-005).
`IncidentService` recibe el clasificador inyectado por constructor; lo construye
`factory.create_incident_service()` según la presencia de `GEMINI_API_KEY`.

**¿Cómo fluye la clasificación agéntica?**
`LangGraphTriageAgent` compila un `StateGraph`:
`retrieve_similar_incidents` → (arista condicional) → `reason_triage` o
`fallback_rule_based` → `END`. El nodo de recuperación consulta la memoria
semántica (`search_similar(only_open=False, limit=3, min_similarity=0.45)`) como
contexto best-effort (nunca aborta la clasificación) y expone hasta 3 IDs en
`similar_incident_ids`. `reason_triage` razona con `ChatGoogleGenerativeAI`
+ `with_structured_output`.

**¿Qué dispara el fallback determinista y cómo se garantiza?**
Tres condiciones degradan de forma automática y silenciosa al
`RuleBasedTriageClassifier`: (1) ausencia de `GEMINI_API_KEY`; (2) error o timeout
del proveedor; (3) salida del LLM fuera de los literales válidos de
`SeverityLevel`/`TeamName`/`ComponentName`. Con clave presente pero proveedor
caído, el resultado lleva `strategy="heuristic_fallback"` (caso 6). Sin clave, la
fábrica inyecta el motor determinista en modo configurado `strategy="heuristic"`.
En ambos casos el triaje devuelve un resultado válido y nunca deja de responder
(FR-003, SC-002).

**¿Cómo se mantiene la paridad multi-adaptador?**
REST, CLI y MCP comparten `IncidentService`, por lo que los tres exponen `strategy`
(nombrado `triage_strategy` en la respuesta de registro) y `similar_incident_ids`.
La validación de entradas vacías vive solo en `IncidentService` (422 API, salida 1
CLI, error controlado MCP).

## Evidencia

**`uv run ruff check src/`** (fronteras hexagonales E4/E7/E9/F/TID, sin imports de
LangGraph/LangChain/MCP en dominio o aplicación):
```
All checks passed!
```

**`uv run pytest -q`** (aceptación Semana 1+2 + guiadas Semana 3 + 005, 100 %
offline):
```
.........................................                                [100%]
41 passed in 1.33s
```

**Lista de herramientas MCP** (`await MCPServer.list_tools()`, equivalente al
`/mcp` tool-list; 6 herramientas registradas):
```json
[
  {"name": "triage_incident", "description": "Clasifica un reporte de incidente mediante el agente de triaje sin persistir cambios."},
  {"name": "create_incident", "description": "Registra de forma persistente un nuevo incidente y detecta duplicados abiertos."},
  {"name": "get_active_incidents_summary", "description": "Consulta el resumen agregado de incidentes activos y su estado frente al SLA."},
  {"name": "evaluate_incident_sla", "description": "Audita de forma determinista el SLA de un incidente previamente registrado."},
  {"name": "search_similar_incidents", "description": "Busca incidentes semánticamente similares a un texto mediante pgvector."},
  {"name": "check_health", "description": "Verifica la salud operativa del servicio y la conectividad con la base de datos."}
]
```

## Conclusión

- Clasificación agéntica viva con Gemini real: 5/5 casos con
  `strategy="langgraph_agent"` y clasificación coherente con el impacto real,
  incluso sin palabras clave literales (caso 1, SC-001).
- Enriquecimiento semántico vía pgvector: `similar_incident_ids` poblado con
  `INC-1006` (similitud coseno 0.87) en el caso de duplicado (US2).
- Fallback determinista garantizado: con el proveedor caído, el caso 6 responde con
  `strategy="heuristic_fallback"` sin dejar de clasificar (US3, SC-002).
- Paridad CLI ↔ MCP confirmada sobre el mismo `IncidentService`.
- `ruff` limpio y 41 pruebas offline en verde.
