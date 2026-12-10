# Bitácora de Evaluación de Agentes (*Graders & Evals*) — Semana 4 (`EVALS_LOG.md`)

**Estudiante(s)**: `[Nombre completo]`
**Fecha**: `2026-12-10`
**Modelos Utilizados (`GEMINI_MODEL` / `GEMINI_JUDGE_MODEL` / `GEMINI_EMBEDDING_MODEL`)**: `gemini-3.5-flash-lite / gemini-2.5-flash / gemini-embedding-001`
**Servidor MLflow (`MLFLOW_TRACKING_URI`)**: `http://localhost:5000`

> ESTADO: suite implementada y verde en modo offline (ruff + pytest). Las corridas
> en vivo de las secciones 1 y 2 requieren Docker (`db-eval` + `mlflow`) y cuota de
> Gemini; ejecutarlas y pegar resultados reales antes de la entrega. Comandos:
>
> ```
> docker compose --profile eval up -d db-eval mlflow
> uv run --env-file .env python -m evals.run_dedup_eval
> uv run --env-file .env python -m evals.run_triage_eval
> ```

---

## 1. Comparación Cuantitativa: *Baseline* Determinista vs. Agentes LangGraph (MLflow 3)

### 1.1 Deduplicación (`incidentops-dedup-evals` — 8 casos)

| Corrida en MLflow | `duplicate_decision_exact/mean` | `short_circuit_strategy/mean` | `dedup_rationale_groundedness/mean` | Observaciones Clave por Caso |
| :--- | :---: | :---: | :---: | :--- |
| `dedup_heuristic_baseline` | | | | |
| `dedup_langgraph_agent` | | | | |

### 1.2 Triaje (`incidentops-triage-evals` — 10 casos)

| Corrida en MLflow | `severity_exact_match/mean` | `team_exact_match/mean` | `domain_contract_and_strategy/mean` | `triage_rationale_quality/mean` | Observaciones Clave por Caso |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `triage_rules_baseline` | | | | | |
| `triage_langgraph_agent` | | | | | |

---

## 2. Auditoría de Calibración Humano-vs-Juez (`triage_rationale_quality` sobre `triage_langgraph_agent`)

| Caso | Severidad / Equipo Obtenidos | Veredicto Humano (`yes`/`no`) | Veredicto Juez LLM (`yes`/`no`) | ¿Acuerdo? | Comentario Crítico / Motivo de Desacuerdo |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `TRIAGE-01` | | | | | |
| `TRIAGE-02` | | | | | |
| `TRIAGE-03` | | | | | |
| `TRIAGE-04` | | | | | |
| `TRIAGE-05` | | | | | |
| `TRIAGE-06` | | | | | |
| `TRIAGE-07` | | | | | |
| `TRIAGE-08` | | | | | |
| `TRIAGE-09` | | | | | |
| `TRIAGE-10` | | | | | |

### Matriz de Confusión 2×2 y Análisis del Juez

- **TP** (Humano=`yes`, Juez=`yes`): `[N]` | **TN** (Humano=`no`, Juez=`no`): `[N]`
- **FP del juez** (Humano=`no`, Juez=`yes`): `[N]` | **FN del juez** (Humano=`yes`, Juez=`no`): `[N]`
- **Acuerdo simple (`(TP + TN) / 10`)**: `[XX%]` *(Opcional: Kappa de Cohen κ = [...])*
- **Propuesta de mejora concreta a la rúbrica del juez**: `[...]`

---

## 3. Análisis Arquitectónico y Metodológico

1. **Elección de Plataforma (`ADR-006`)**: `[MLflow 3 autohospedado frente a LangSmith / Arize Phoenix / Langfuse; cómo Ruff TID251 protege el núcleo hexagonal frente a mlflow.]`
2. **Sesgos del *LLM-as-a-Judge***: `[Separar GEMINI_JUDGE_MODEL de GEMINI_MODEL y generate_rationale_first=True; por qué el acuerdo simple engaña si casi todo es "yes".]`
3. **Orden Causal (`ADR-006` → Constitución → Spec Kit `006`)**: `[Qué clarificó /speckit.clarify y qué previno /speckit.analyze.]`

---

## 4. Evidencia de Verificación

### 4.1 Análisis Estático (`uv run ruff check src/ evals/ tests/`) y Suite *Offline* (`uv run pytest -v`)

```text
[Pega aquí la salida completa de uv run ruff check src/ evals/ tests/ y uv run pytest -v con el 100% en PASSED]
```

### 4.2 Salidas de Consola de las Corridas en MLflow (`run_dedup_eval` y `run_triage_eval`)

```text
[Pega aquí los resúmenes comparativos impresos en consola y lo verificado en http://localhost:5000]
```
