"""Esquemas Pydantic v2 de la API REST de IncidentOps."""

from datetime import datetime
from typing import List, Literal, Optional, Tuple

from pydantic import BaseModel

from src.domain.models import ComponentName, IncidentStatus, SeverityLevel, TeamName


class HealthResponse(BaseModel):
    """Estado de salud operativa y conectividad de la base de datos."""

    status: Literal["ok", "error"]
    database: Literal["connected", "unavailable"]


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
    strategy: str
    similar_incident_ids: Tuple[str, ...]

    model_config = {"from_attributes": True}


class CreateIncidentRequest(BaseModel):
    """Cuerpo del registro de un incidente."""

    title: str
    raw_text: str
    incident_id: Optional[str] = None
    created_at: Optional[datetime] = None


class IncidentCreatedResponse(BaseModel):
    """Resultado del registro con clasificación y señal de duplicado."""

    incident_id: str
    title: str
    component: ComponentName
    severity: SeverityLevel
    recommended_team: TeamName
    duplicate_group_key: str
    rationale: str
    consistency_ratio: float
    status: IncidentStatus
    created_at: datetime
    is_duplicate: bool
    duplicate_of: Optional[str] = None
    triage_strategy: str
    similar_incident_ids: Tuple[str, ...]

    model_config = {"from_attributes": True}


class SLAEvaluationResponse(BaseModel):
    """Evaluación determinista del SLA de un incidente registrado."""

    incident_id: str
    severity: SeverityLevel
    elapsed_minutes: int
    allowed_minutes: int
    remaining_minutes: int
    is_breached: bool
    requires_escalation: bool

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
