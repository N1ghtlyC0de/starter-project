"""Adaptador primario HTTP: expone triaje y resumen de activos como REST."""

from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Query

from src.adapters.inbound.api.schemas import (
    ActiveIncidentsSummaryResponse,
    TriageRequest,
    TriageResponse,
)
from src.adapters.outbound.factory import build_repository
from src.application.ports import IncidentRepositoryPort
from src.application.services import IncidentService, ValidationError


def create_app(repository: Optional[IncidentRepositoryPort] = None) -> FastAPI:
    """Construye la aplicación FastAPI inyectando el repositorio elegido."""
    app = FastAPI(title="IncidentOps — Triaje", version="0.1.0")
    service = IncidentService(
        repository=repository if repository is not None else build_repository()
    )

    @app.post("/api/v1/incidents/triage", response_model=TriageResponse)
    def triage(request: TriageRequest) -> TriageResponse:
        try:
            resultado = service.triage_incident(request.incident_id, request.raw_text)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return TriageResponse.model_validate(resultado)

    @app.get(
        "/api/v1/incidents/summary", response_model=ActiveIncidentsSummaryResponse
    )
    def summary(
        component: Optional[str] = Query(default=None),
        reference_time: Optional[datetime] = Query(default=None),
    ) -> ActiveIncidentsSummaryResponse:
        resultado = service.get_active_incidents_summary(
            component_filter=component, reference_time=reference_time
        )
        return ActiveIncidentsSummaryResponse.model_validate(resultado)

    return app
