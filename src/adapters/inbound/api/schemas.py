"""Esquemas Pydantic v2 de la API REST de IncidentOps."""

from typing import List

from pydantic import BaseModel

from src.domain.models import ComponentName, IncidentStatus, SeverityLevel, TeamName


class TriageRequest(BaseModel):
    """Cuerpo exacto de la petición de triaje."""

    incident_id: str
    raw_text: str


class TriageResponse(BaseModel):
    """Resultado del triaje directamente en el cuerpo de la respuesta."""

    incident_id: str
    severity: SeverityLevel
    component: ComponentName
    recommended_team: TeamName
    duplicate_group_key: str
    rationale: str
    consistency_ratio: float

    model_config = {"from_attributes": True}


class IncidentSummaryItem(BaseModel):
    """Detalle de un incidente activo dentro del resumen."""

    title: str
    component: str
    severity: SeverityLevel
    status: IncidentStatus
    elapsed_minutes: int
    requires_escalation: bool

    model_config = {"from_attributes": True}


class ActiveIncidentsSummaryResponse(BaseModel):
    """Resumen global de incidentes activos."""

    total_active: int
    breached_count: int
    incidents: List[IncidentSummaryItem]

    model_config = {"from_attributes": True}
