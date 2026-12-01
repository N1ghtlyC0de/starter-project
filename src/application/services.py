"""Casos de uso compartidos de IncidentOps (independientes de frameworks)."""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from src.application.ports import IncidentRepositoryPort
from src.domain.models import IncidentStatus, SeverityLevel, TriageResult
from src.domain.sla_calculator import evaluate_sla_status
from src.domain.triage_rules import classify_incident_report


class ValidationError(Exception):
    """Datos de entrada inválidos para un caso de uso."""


@dataclass(frozen=True)
class ActiveIncidentDetail:
    """Detalle observable de un incidente activo en el resumen."""

    title: str
    component: str
    severity: SeverityLevel
    status: IncidentStatus
    elapsed_minutes: int
    requires_escalation: bool


@dataclass(frozen=True)
class ActiveIncidentsSummary:
    """Resultado agregado de la consulta de incidentes activos."""

    total_active: int
    breached_count: int
    incidents: List[ActiveIncidentDetail]


class IncidentService:
    """Orquesta el triaje y el resumen activo sin depender de adaptadores."""

    def __init__(self, repository: Optional[IncidentRepositoryPort] = None) -> None:
        self._repository = repository

    def triage_incident(self, incident_id: str, raw_text: str) -> TriageResult:
        """Clasifica un reporte validando que ambos campos tengan contenido."""
        if not incident_id.strip():
            raise ValidationError("El identificador del incidente no puede estar vacío.")
        if not raw_text.strip():
            raise ValidationError("El texto del reporte no puede estar vacío.")
        return classify_incident_report(incident_id, raw_text)

    def get_active_incidents_summary(
        self,
        component_filter: Optional[str] = None,
        reference_time: Optional[datetime] = None,
    ) -> ActiveIncidentsSummary:
        """Resume los incidentes activos aplicando las reglas del dominio de SLA."""
        if self._repository is None:
            raise RuntimeError("La consulta de resumen requiere un repositorio.")

        normalized_filter = component_filter.strip() if component_filter else ""
        active = self._repository.list_active_incidents(
            normalized_filter if normalized_filter else None
        )
        reference = reference_time or datetime.now()

        details: List[ActiveIncidentDetail] = []
        breached_count = 0
        for incident in active:
            evaluation = evaluate_sla_status(incident, reference_time=reference)
            if evaluation.is_breached:
                breached_count += 1
            details.append(
                ActiveIncidentDetail(
                    title=incident.title,
                    component=incident.component,
                    severity=incident.severity,
                    status=incident.status,
                    elapsed_minutes=evaluation.elapsed_minutes,
                    requires_escalation=evaluation.requires_escalation,
                )
            )

        return ActiveIncidentsSummary(
            total_active=len(details),
            breached_count=breached_count,
            incidents=details,
        )
