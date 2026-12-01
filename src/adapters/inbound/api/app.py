"""Adaptador primario HTTP: expone triaje y resumen de activos como REST."""

from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, Response

from src.adapters.inbound.api.schemas import (
    ActiveIncidentsSummaryResponse,
    CreateIncidentRequest,
    HealthResponse,
    IncidentCreatedResponse,
    SLAEvaluationResponse,
    TriageRequest,
    TriageResponse,
)
from src.adapters.outbound.factory import create_repository
from src.application.ports import IncidentRepositoryPort
from src.application.services import (
    IncidentAlreadyExistsError,
    IncidentNotFoundError,
    IncidentService,
    InvalidReferenceTimeError,
    ValidationError,
)


def create_app(repository: Optional[IncidentRepositoryPort] = None) -> FastAPI:
    """Construye la aplicación FastAPI inyectando el repositorio elegido."""
    app = FastAPI(title="IncidentOps — Triaje", version="0.1.0")
    service = IncidentService(
        repository=repository if repository is not None else create_repository()
    )

    @app.get("/health", response_model=HealthResponse)
    def health(response: Response) -> HealthResponse:
        if service.check_health():
            return HealthResponse(status="ok", database="connected")
        response.status_code = 503
        return HealthResponse(status="error", database="unavailable")

    @app.post("/api/v1/incidents/triage", response_model=TriageResponse)
    def triage(request: TriageRequest) -> TriageResponse:
        try:
            resultado = service.triage_incident(request.incident_id, request.raw_text)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return TriageResponse.model_validate(resultado)

    @app.post(
        "/api/v1/incidents",
        response_model=IncidentCreatedResponse,
        status_code=201,
    )
    def create_incident(request: CreateIncidentRequest) -> IncidentCreatedResponse:
        try:
            resultado = service.create_incident(
                title=request.title,
                raw_text=request.raw_text,
                incident_id=request.incident_id,
                created_at=request.created_at,
            )
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except IncidentAlreadyExistsError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        return IncidentCreatedResponse.model_validate(resultado)

    @app.get(
        "/api/v1/incidents/{incident_id}/sla", response_model=SLAEvaluationResponse
    )
    def incident_sla(
        incident_id: str,
        reference_time: Optional[datetime] = Query(default=None),
    ) -> SLAEvaluationResponse:
        try:
            resultado = service.evaluate_incident_sla(incident_id, reference_time)
        except IncidentNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except InvalidReferenceTimeError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return SLAEvaluationResponse.model_validate(resultado)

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
