"""Adaptador primario HTTP: expone el triaje como API REST."""

from fastapi import FastAPI, HTTPException

from src.adapters.inbound.api.schemas import TriageRequest, TriageResponse
from src.application.services import IncidentService, ValidationError


def create_app() -> FastAPI:
    """Construye la aplicación FastAPI con el caso de uso de triaje."""
    app = FastAPI(title="IncidentOps — Triaje", version="0.1.0")
    service = IncidentService()

    @app.post("/api/v1/incidents/triage", response_model=TriageResponse)
    def triage(request: TriageRequest) -> TriageResponse:
        try:
            resultado = service.triage_incident(request.incident_id, request.raw_text)
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return TriageResponse.model_validate(resultado)

    return app
