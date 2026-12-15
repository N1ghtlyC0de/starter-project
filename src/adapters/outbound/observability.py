"""Observabilidad opt-in de agentes vía MLflow 3 (Semana 5, Bloque 1.1).

Mitiga el riesgo de *Repudiation* (no poder auditar qué recuperó ni por qué decidió
el agente) activando trazas detalladas detrás de `MLFLOW_TRACING_ENABLED=false` por
defecto. La instrumentación vive **exclusivamente** en `src/adapters/outbound/` para
no violar las fronteras hexagonales Ruff `TID251`: `src/domain/`, `src/application/`
y `src/adapters/inbound/` tienen prohibido importar `mlflow`.

Diseño opt-in e idempotente:
- Con `MLFLOW_TRACING_ENABLED=false` (defecto) todas las funciones son no-op y no
  importan `mlflow`, de modo que `pytest`, la CLI y CI permanecen 100 % offline.
- Con `MLFLOW_TRACING_ENABLED=true` se activa `mlflow.langchain.autolog(...)` una
  sola vez (guardado por un flag de módulo) y se adjuntan atributos de seguridad al
  span activo cuando existe.
"""

import os
from typing import Any, Dict, Optional

# Guarda de idempotencia: el autologging se configura una única vez por proceso.
_TRACING_CONFIGURED = False

_TRUE_VALUES = frozenset({"1", "true", "yes", "on"})
DEFAULT_EXPERIMENT_NAME = "incidentops-agents"


def is_mlflow_tracing_enabled() -> bool:
    """Indica si la trazabilidad MLflow está activa (``MLFLOW_TRACING_ENABLED``).

    Por defecto es `False`: la observabilidad es estrictamente opt-in para no
    contaminar pruebas offline ni CI.
    """
    raw = (os.environ.get("MLFLOW_TRACING_ENABLED") or "").strip().lower()
    return raw in _TRUE_VALUES


def configure_mlflow_tracing(
    tracking_uri: Optional[str] = None,
    experiment_name: Optional[str] = None,
) -> bool:
    """Activa el autologging de LangChain/LangGraph en MLflow si está habilitado.

    No-op (y sin importar `mlflow`) cuando `MLFLOW_TRACING_ENABLED` es falso. Cuando
    está activo, importa `mlflow`, fija el *tracking URI* y el experimento, y llama a
    `mlflow.langchain.autolog(log_traces=True, silent=True)` una sola vez por proceso
    (idempotente). Es seguro invocarla desde la fábrica y desde el `__init__` de cada
    agente: llamadas repetidas no reconfiguran el autologging.

    Args:
        tracking_uri: URI del servidor de tracking. Si es `None`, usa
            `MLFLOW_TRACKING_URI` del entorno (o el defecto de MLflow).
        experiment_name: Nombre del experimento. Si es `None`, usa
            `DEFAULT_EXPERIMENT_NAME`.

    Returns:
        `True` si el autologging quedó activo tras esta llamada; `False` si la
        trazabilidad está deshabilitada.
    """
    global _TRACING_CONFIGURED

    if not is_mlflow_tracing_enabled():
        return False

    if _TRACING_CONFIGURED:
        return True

    import mlflow  # import perezoso: solo cuando la trazabilidad está activa.

    resolved_uri = tracking_uri or os.environ.get("MLFLOW_TRACKING_URI")
    if resolved_uri:
        mlflow.set_tracking_uri(resolved_uri)
    mlflow.set_experiment(experiment_name or DEFAULT_EXPERIMENT_NAME)
    mlflow.langchain.autolog(log_traces=True, silent=True)

    _TRACING_CONFIGURED = True
    return True


def record_trace_attributes(attributes: Dict[str, Any]) -> None:
    """Adjunta atributos serializables al span activo de MLflow, si existe.

    No-op silencioso cuando la trazabilidad está deshabilitada, cuando no hay span
    activo o ante cualquier error del backend: la observabilidad nunca debe tumbar la
    ruta de negocio del agente. Los atributos (p. ej. `guardrail.injection_detected`,
    `guardrail.flags`, `guardrail.candidate_ids`) quedan como evidencia anti-*Repudiation*.
    """
    if not attributes or not is_mlflow_tracing_enabled():
        return

    try:
        import mlflow

        span = mlflow.get_current_active_span()
        if span is None:
            return
        span.set_attributes(_coerce_serializable(attributes))
    except Exception:  # noqa: BLE001 — la observabilidad nunca interrumpe el negocio.
        return


def _coerce_serializable(attributes: Dict[str, Any]) -> Dict[str, Any]:
    """Normaliza valores a tipos serializables (listas en vez de tuplas/sets)."""
    coerced: Dict[str, Any] = {}
    for key, value in attributes.items():
        if isinstance(value, (tuple, set, frozenset)):
            coerced[key] = list(value)
        else:
            coerced[key] = value
    return coerced
