"""Motor determinista de cálculo y evaluación de SLA para IncidentOps."""

from datetime import datetime, time, timedelta, timezone
from typing import Dict

from src.domain.models import Incident, SLAEvaluation, SLARule, SeverityLevel

BUSINESS_START_HOUR = 8
BUSINESS_END_HOUR = 18
WEEKEND_START_WEEKDAY = 5

SLA_POLICY_TABLE: Dict[SeverityLevel, SLARule] = {
    "P0": SLARule(severity="P0", max_resolution_minutes=60, operates_24x7=True),
    "P1": SLARule(severity="P1", max_resolution_minutes=240, operates_24x7=True),
    "P2": SLARule(severity="P2", max_resolution_minutes=480, operates_24x7=False),
    "P3": SLARule(severity="P3", max_resolution_minutes=1440, operates_24x7=False),
}


def get_sla_rule_for_severity(severity: SeverityLevel) -> SLARule:
    """Obtiene la regla de SLA aplicable a una severidad validada contra la tabla."""
    if severity not in SLA_POLICY_TABLE:
        raise ValueError(f"Severidad no válida: {severity}")
    return SLA_POLICY_TABLE[severity]


def normalize_to_naive_utc(value: datetime) -> datetime:
    """Normaliza una marca de tiempo para comparar siempre instantes naive en UTC.

    Una marca con zona (aware) se convierte a UTC y se le retira la zona; una marca
    sin zona (naive) se interpreta directamente como UTC. Así se evita comparar
    marcas mezcladas sin alterar las firmas públicas del módulo.
    """
    if value.tzinfo is not None and value.utcoffset() is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def _calculate_business_minutes(start: datetime, end: datetime) -> int:
    """Calcula los minutos hábiles transcurridos entre dos marcas de tiempo.

    Contabiliza únicamente las intersecciones dentro del horario laboral
    (lunes a viernes de 08:00:00 a 18:00:00) mediante iteración diaria O(D),
    donde D es el número de días calendario entre `start` y `end`. Los segundos
    hábiles se acumulan entre jornadas antes de truncar a minutos enteros para
    evitar pérdida acumulada de fracciones de minuto.
    """
    if end <= start:
        return 0

    total_business_seconds = 0.0
    current_date = start.date()
    end_date = end.date()
    business_start_time = time(BUSINESS_START_HOUR, 0, 0)
    business_end_time = time(BUSINESS_END_HOUR, 0, 0)

    while current_date <= end_date:
        if current_date.weekday() < WEEKEND_START_WEEKDAY:
            window_start = datetime.combine(
                current_date, business_start_time, tzinfo=start.tzinfo
            )
            window_end = datetime.combine(
                current_date, business_end_time, tzinfo=start.tzinfo
            )
            effective_start = max(start, window_start)
            effective_end = min(end, window_end)

            if effective_end > effective_start:
                total_business_seconds += (
                    effective_end - effective_start
                ).total_seconds()

        current_date += timedelta(days=1)

    return int(total_business_seconds // 60)


def evaluate_sla_status(incident: Incident, reference_time: datetime) -> SLAEvaluation:
    """Evalúa si un incidente ha incumplido su SLA o requiere escalamiento preventivo.

    Args:
        incident: Entidad del incidente a evaluar.
        reference_time: Marca de tiempo actual o de cierre contra la cual medir.

    Returns:
        SLAEvaluation con los minutos transcurridos, restantes y banderas de estado.
    """
    rule = get_sla_rule_for_severity(incident.severity)
    created_at = normalize_to_naive_utc(incident.created_at)
    end_time = normalize_to_naive_utc(incident.resolved_at or reference_time)

    if end_time < created_at:
        raise ValueError("El tiempo de referencia no puede ser anterior a la creación.")

    if rule.operates_24x7:
        delta_seconds = (end_time - created_at).total_seconds()
        elapsed_minutes = int(delta_seconds // 60)
    else:
        elapsed_minutes = _calculate_business_minutes(created_at, end_time)

    remaining_minutes = rule.max_resolution_minutes - elapsed_minutes
    is_breached = elapsed_minutes > rule.max_resolution_minutes

    escalation_limit = int(
        rule.max_resolution_minutes * rule.escalation_threshold_ratio
    )
    requires_escalation = (
        incident.status != "RESOLVED"
        and incident.resolved_at is None
        and elapsed_minutes >= escalation_limit
    )

    return SLAEvaluation(
        incident_id=incident.incident_id,
        severity=incident.severity,
        elapsed_minutes=elapsed_minutes,
        allowed_minutes=rule.max_resolution_minutes,
        remaining_minutes=remaining_minutes,
        is_breached=is_breached,
        requires_escalation=requires_escalation,
    )

