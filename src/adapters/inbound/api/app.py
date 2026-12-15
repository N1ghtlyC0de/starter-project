"""Adaptador primario HTTP: expone triaje y resumen de activos como REST."""

from datetime import datetime
import hmac
import logging
import os
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse

from src.adapters.inbound.api.schemas import (
    ActiveIncidentsSummaryResponse,
    CreateIncidentRequest,
    HealthResponse,
    IncidentCreatedResponse,
    SLAEvaluationResponse,
    TriageRequest,
    TriageResponse,
)
from src.adapters.outbound.factory import create_incident_service
from src.application.ports import IncidentRepositoryPort
from src.application.services import (
    IncidentAlreadyExistsError,
    IncidentNotFoundError,
    InvalidReferenceTimeError,
    ValidationError,
)

logger = logging.getLogger("incidentops.api")

GENERIC_ERROR_MESSAGE = "Error interno inesperado al procesar la solicitud."


def _configured_api_key() -> str:
    """Lee `INCIDENTOPS_API_KEY`; vacía o ausente => API abierta (compatibilidad)."""
    return (os.environ.get("INCIDENTOPS_API_KEY") or "").strip()


def _verify_optional_api_key(x_api_key: Optional[str] = Header(default=None)) -> None:
    """Dependencia opcional de autenticación por `X-API-Key` (V4, OWASP API Security).

    - Si `INCIDENTOPS_API_KEY` está vacía: no exige clave (compatibilidad abierta).
    - Si tiene valor: exige `X-API-Key` válido (comparación en tiempo constante con
      `hmac.compare_digest`), devolviendo `401` si falta o no coincide.
    """
    configured = _configured_api_key()
    if not configured:
        return
    if not x_api_key or not hmac.compare_digest(x_api_key, configured):
        raise HTTPException(status_code=401, detail="API key inválida o ausente.")


def create_app(repository: Optional[IncidentRepositoryPort] = None) -> FastAPI:
    """Construye la aplicación FastAPI inyectando el repositorio elegido."""
    app = FastAPI(title="IncidentOps — Triaje", version="0.1.0")
    service = create_incident_service(repository=repository)

    @app.exception_handler(Exception)
    async def _unhandled_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        """Devuelve 500 genérico sin filtrar stacktraces ni cadenas de conexión."""
        logger.error("Error no manejado en %s: %r", request.url.path, exc)
        return JSONResponse(
            status_code=500, content={"detail": GENERIC_ERROR_MESSAGE}
        )

    @app.get("/health", response_model=HealthResponse)
    def health(response: Response) -> HealthResponse:
        if service.check_health():
            return HealthResponse(status="ok", database="connected")
        response.status_code = 503
        return HealthResponse(status="error", database="unavailable")

    @app.post(
        "/api/v1/incidents/triage",
        response_model=TriageResponse,
        dependencies=[Depends(_verify_optional_api_key)],
    )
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
        dependencies=[Depends(_verify_optional_api_key)],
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
        "/api/v1/incidents/{incident_id}/sla",
        response_model=SLAEvaluationResponse,
        dependencies=[Depends(_verify_optional_api_key)],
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
        "/api/v1/incidents/summary",
        response_model=ActiveIncidentsSummaryResponse,
        dependencies=[Depends(_verify_optional_api_key)],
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
