"""Casos de uso compartidos de IncidentOps (independientes de frameworks)."""

from src.domain.models import TriageResult
from src.domain.triage_rules import classify_incident_report


class ValidationError(Exception):
    """Datos de entrada inválidos para un caso de uso."""


class IncidentService:
    """Orquesta el triaje determinista sin persistencia ni dependencias externas."""

    def triage_incident(self, incident_id: str, raw_text: str) -> TriageResult:
        """Clasifica un reporte validando que ambos campos tengan contenido."""
        if not incident_id.strip():
            raise ValidationError("El identificador del incidente no puede estar vacío.")
        if not raw_text.strip():
            raise ValidationError("El texto del reporte no puede estar vacío.")
        return classify_incident_report(incident_id, raw_text)
