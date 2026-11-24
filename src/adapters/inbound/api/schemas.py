"""Esquemas Pydantic v2 de la API REST de triaje."""

from pydantic import BaseModel

from src.domain.models import ComponentName, SeverityLevel, TeamName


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
