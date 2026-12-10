"""Plano de evaluación de agentes de IncidentOps (ADR-006, Hito 006).

Todo el código de evaluación vive aquí, fuera de `src/`. La dirección de
dependencia es siempre `evals/ → src/`, nunca al revés. Ruff (TID251) prohíbe
importar `mlflow` dentro de `src/`.
"""
