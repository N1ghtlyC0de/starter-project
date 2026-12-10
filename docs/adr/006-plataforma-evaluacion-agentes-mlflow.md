# ADR-006: Plataforma de evaluación de agentes autohospedada (MLflow 3)

- **Estado**: Aceptado
- **Fecha**: 2026-12-10
- **Autor(es)**: Equipo IncidentOps
- **Reemplaza a**: *(ninguno; amplía ADR-003/ADR-005 añadiendo un plano de evaluación externo al núcleo)*

---

## 1. Contexto y Problema

Desde el Hito 005 IncidentOps convive con dos clasificadores por puerto: el motor
determinista (`RuleBasedTriageClassifier`, `HeuristicDuplicateDetector`) y los agentes
LangGraph (`LangGraphTriageAgent`, `LangGraphDuplicateDetector`). Las pruebas unitarias
`offline` verifican el **cableado** del grafo (que el nodo llame al puerto, que el
fallback dispare, que el JSON respete el contrato), pero sustituyen al LLM y a pgvector
por dobles deterministas. No miden la **calidad real y no determinista** del sistema
completo (recuperación vectorial + prompt + modelo) sobre un conjunto representativo de
casos con verdad de referencia.

Necesitamos una plataforma que compare cuantitativamente baseline por reglas frente a
agente, sobre métricas exactas (severidad, equipo, contrato/estrategia) y sobre calidad
de la justificación (`rationale`) mediante un LLM-as-a-Judge, con dos restricciones
estructurales duras: (a) no acoplar `src/domain/` ni `src/application/` a librerías de
evaluación, y (b) no alterar los datos de la base operativa `db` (:5432). La decisión a
tomar es **qué plataforma de evaluación adoptar y cómo aislarla** del núcleo hexagonal,
sin depender de licencias pagas ni cuentas externas.

---

## 2. Opciones Consideradas

1. **Opción A — MLflow 3 autohospedado** (`ghcr.io/mlflow/mlflow:v3.18.0`):
   - *Ventajas*: un único contenedor liviano sobre SQLite activable bajo
     `profiles: ["eval"]`; licencia Apache 2.0 sin funciones de autohospedaje
     bloqueadas; SDK unificado `mlflow.genai.evaluate()`, `@scorer` y `make_judge`
     con soporte nativo del proveedor `gemini:/` usando `GEMINI_API_KEY`.
   - *Desventajas*: UI menos especializada en trazas de agente que LangSmith; obliga a
     fijar la versión de API `mlflow.genai` (cambia entre menores).
2. **Opción B — LangSmith** (`langsmith` + `openevals`/`agentevals`):
   - *Ventajas*: estándar nativo del ecosistema LangChain; evaluación de trayectorias.
   - *Desventajas*: plan gratuito solo en la nube; el autohospedaje es un complemento
     Enterprise **pago** que exige Kubernetes/Helm. Incompatible con "local y gratuito".
3. **Opción C — Arize Phoenix**:
   - *Ventajas*: un contenedor liviano sobre OpenTelemetry/OpenInference.
   - *Desventajas*: Elastic License 2.0 (source-available, no OSI); ecosistema partido en
     varios paquetes (`phoenix-client`, `phoenix-evals`, `openinference-*`).
4. **Opción D — Langfuse autohospedado**:
   - *Ventajas*: núcleo MIT, UI muy completa con datasets y LLM-as-a-Judge.
   - *Desventajas*: su Compose despliega 6–7 contenedores (web, worker, PostgreSQL,
     ClickHouse, Redis, MinIO) con alto consumo de RAM, inviable en portátiles de curso.

---

## 3. Decisión Arquitectónica

Se adopta la **Opción A — MLflow 3 autohospedado**. El código de evaluación reside en un
directorio nuevo `evals/`, **fuera** de `src/`. Los contenedores de evaluación (`db-eval`
con pgvector en :5433 y `mlflow` en :5000) viven bajo `profiles: ["eval"]` en
`docker-compose.yml`, de modo que `docker compose up -d` sigue levantando solo la
aplicación. Ruff (TID251) prohíbe importar `mlflow` en `src/domain/`, `src/application/` y
`src/adapters/inbound/`, preservando la frontera hexagonal.

```mermaid
flowchart TB
  subgraph nucleo["src/ (núcleo hexagonal — ADR-003/005)"]
    domain["domain/ (puro)"]
    application["application/ (puertos)"]
    adapters["adapters/ (in/out)"]
  end
  subgraph operativo["perfil por defecto"]
    db[("db :5432<br/>operativa")]
  end
  subgraph evalplane["perfil eval (ADR-006)"]
    evals["evals/ (datasets, scorers, runners)"]
    dbeval[("db-eval :5433<br/>incidentops_eval")]
    mlflow["mlflow :5000"]
  end
  application --> domain
  adapters --> application
  adapters --> db
  evals --> adapters
  evals --> dbeval
  evals --> mlflow
  nucleo -. "Ruff TID251: prohíbe import mlflow" .- evalplane
```

La dirección de dependencia es siempre `evals/ → src/` (la evaluación consume los
adaptadores de producción, nunca al revés). `evals/` nunca toca `db`; opera solo sobre
`db-eval`, con una guarda explícita que exige esquema PostgreSQL, nombre de base
terminado en `_eval` y distinto de `DATABASE_URL`.

---

## 4. Consecuencias y Trade-offs

- **Positivas**: decisiones de modelo respaldadas por métricas reproducibles; detección de
  regresiones de exactitud y de costo (degradación silenciosa a `heuristic_fallback`, uso
  de `semantic_short_circuit`); aislamiento físico total de los datos operativos; cero
  licencias pagas ni cuentas externas; el núcleo hexagonal queda protegido por Ruff.
- **Negativas / Trade-offs**: se asume un contenedor y un volumen adicionales en el perfil
  de evaluación; dependencia nueva `mlflow` en `pyproject.toml` (solo para `evals/`);
  acoplamiento a la API `mlflow.genai` cuya superficie cambia entre versiones menores;
  el LLM-as-a-Judge introduce sus propios sesgos (auto-preferencia, verbosidad) que exigen
  separar `GEMINI_JUDGE_MODEL` de `GEMINI_MODEL` y auditar al juez contra juicio humano.
