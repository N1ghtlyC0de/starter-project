"""Entidades de dominio y tipos de datos para IncidentOps."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Literal, Optional, Tuple

SeverityLevel = Literal["P0", "P1", "P2", "P3"]
IncidentStatus = Literal["OPEN", "IN_PROGRESS", "ESCALATION_REQUIRED", "RESOLVED"]

ComponentName = Literal[
    "payments-gateway",
    "auth-identity",
    "database-cluster",
    "infra-certificates",
    "frontend-ui",
    "reporting-api",
]

TeamName = Literal[
    "Backend-Core",
    "Platform-SRE",
    "Data-DBA",
    "Security-IAM",
]


@dataclass(frozen=True)
class SLARule:
    """Define el acuerdo de nivel de servicio (SLA) para un nivel de severidad."""

    severity: SeverityLevel
    max_resolution_minutes: int
    operates_24x7: bool
    escalation_threshold_ratio: float = 0.75


@dataclass
class Incident:
    """Representa un incidente registrado en la plataforma IncidentOps."""

    incident_id: str
    title: str
    component: str
    severity: SeverityLevel
    status: IncidentStatus
    created_at: datetime
    resolved_at: Optional[datetime] = None
    recommended_team: Optional[TeamName] = None
    duplicate_group_key: Optional[str] = None


@dataclass(frozen=True)
class SLAEvaluation:
    """Resultado determinista de la evaluación de SLA de un incidente."""

    incident_id: str
    severity: SeverityLevel
    elapsed_minutes: int
    allowed_minutes: int
    remaining_minutes: int
    is_breached: bool
    requires_escalation: bool


@dataclass
class TriageResult:
    """Resultado estructurado producido por el clasificador de triaje con IA."""

    incident_id: str
    severity: SeverityLevel
    component: ComponentName
    recommended_team: TeamName
    duplicate_group_key: str
    rationale: str
    consistency_ratio: float = 1.0
    strategy: str = "heuristic"
    similar_incident_ids: Tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class SimilarIncidentMatch:
    """Coincidencia semántica entre un texto de consulta y un incidente indexado."""

    incident_id: str
    title: str
    component: str
    status: IncidentStatus
    similarity_score: float
    snippet: str


@dataclass(frozen=True)
class DuplicateDetectionResult:
    """Veredicto estructurado de la detección de duplicados abiertos."""

    is_duplicate: bool
    duplicate_of: List[str]
    strategy: str
    rationale: str
    candidate_ids: List[str]

