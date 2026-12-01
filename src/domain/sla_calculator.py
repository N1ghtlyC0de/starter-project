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


if __name__ == "__main__":
    # 1. P0 y P1 operan en calendario continuo 24/7 (incluyendo fines de semana)
    p0_incident = Incident(
        incident_id="INC-P0-24X7",
        title="Caída total de pasarela de pagos",
        component="payments-gateway",
        severity="P0",
        status="OPEN",
        created_at=datetime(2026, 11, 7, 2, 0, 0),  # Sábado 02:00
    )
    p0_eval = evaluate_sla_status(
        p0_incident, reference_time=datetime(2026, 11, 7, 2, 45, 0)
    )
    assert p0_eval.elapsed_minutes == 45
    assert p0_eval.remaining_minutes == 15
    assert p0_eval.is_breached is False
    assert p0_eval.requires_escalation is True  # 45 >= int(60 * 0.75)

    p1_incident = Incident(
        incident_id="INC-P1-24X7",
        title="Degradación severa en autenticación",
        component="auth-service",
        severity="P1",
        status="INVESTIGATING",
        created_at=datetime(2026, 11, 8, 22, 0, 0),  # Domingo 22:00
    )
    p1_eval = evaluate_sla_status(
        p1_incident, reference_time=datetime(2026, 11, 9, 2, 30, 0)
    )  # Lunes 02:30 -> 270 min continuos
    assert p1_eval.elapsed_minutes == 270
    assert p1_eval.remaining_minutes == -30
    assert p1_eval.is_breached is True
    assert p1_eval.requires_escalation is True

    # 2. P2 creado viernes fuera de horario (18:30) -> lunes 08:30 = 30 min hábiles
    p2_friday_after_hours = Incident(
        incident_id="INC-P2-FRI",
        title="Cola de reportes con latencia",
        component="reporting-worker",
        severity="P2",
        status="OPEN",
        created_at=datetime(2026, 11, 6, 18, 30, 0),  # Viernes 18:30
    )
    p2_friday_eval = evaluate_sla_status(
        p2_friday_after_hours, reference_time=datetime(2026, 11, 9, 8, 30, 0)
    )  # Lunes 08:30
    assert p2_friday_eval.elapsed_minutes == 30
    assert p2_friday_eval.remaining_minutes == 450
    assert p2_friday_eval.is_breached is False
    assert p2_friday_eval.requires_escalation is False

    # 3. P2 creado en fin de semana (sábado) evaluado el domingo = 0 min hábiles
    p2_weekend = Incident(
        incident_id="INC-P2-WKND",
        title="Error intermitente en webhook secundario",
        component="webhooks",
        severity="P2",
        status="OPEN",
        created_at=datetime(2026, 11, 7, 10, 0, 0),  # Sábado 10:00
    )
    p2_weekend_eval = evaluate_sla_status(
        p2_weekend, reference_time=datetime(2026, 11, 8, 15, 0, 0)
    )  # Domingo 15:00
    assert p2_weekend_eval.elapsed_minutes == 0
    assert p2_weekend_eval.remaining_minutes == 480
    assert p2_weekend_eval.is_breached is False
    assert p2_weekend_eval.requires_escalation is False

    # 4. P3 cruzando dos fines de semana completos
    # Mié 4 nov 12:00 -> 18:00 (360) + Jue 5 (600) + Vie 6 (600) + [Sáb 7, Dom 8 = 0]
    # + Lun 9..Vie 13 (5 * 600 = 3000) + [Sáb 14, Dom 15 = 0] + Lun 16 08:00..12:00 (240)
    # Total = 4800 minutos hábiles
    p3_two_weekends = Incident(
        incident_id="INC-P3-MULTI-WKND",
        title="Actualización pendiente de certificados internos",
        component="internal-pki",
        severity="P3",
        status="OPEN",
        created_at=datetime(2026, 11, 4, 12, 0, 0),
    )
    p3_eval = evaluate_sla_status(
        p3_two_weekends, reference_time=datetime(2026, 11, 16, 12, 0, 0)
    )
    assert p3_eval.elapsed_minutes == 4800
    assert p3_eval.remaining_minutes == -3360
    assert p3_eval.is_breached is True
    assert p3_eval.requires_escalation is True

    # 5. P2 vencido abierto mantiene requires_escalation=True (regresión bug corregido)
    p2_breached_open = Incident(
        incident_id="INC-P2-BREACHED",
        title="Fallo de sincronización de inventario",
        component="inventory-sync",
        severity="P2",
        status="INVESTIGATING",
        created_at=datetime(2026, 11, 9, 8, 0, 0),  # Lunes 08:00
    )
    p2_breached_eval = evaluate_sla_status(
        p2_breached_open, reference_time=datetime(2026, 11, 9, 17, 0, 0)
    )  # Lunes 17:00 -> 540 min > 480 min
    assert p2_breached_eval.elapsed_minutes == 540
    assert p2_breached_eval.remaining_minutes == -60
    assert p2_breached_eval.is_breached is True
    assert p2_breached_eval.requires_escalation is True

    # 6. P2 con resolved_at asignado congela el reloj y fuerza requires_escalation=False
    p2_resolved = Incident(
        incident_id="INC-P2-RESOLVED",
        title="Fallo de sincronización resuelto",
        component="inventory-sync",
        severity="P2",
        status="RESOLVED",
        created_at=datetime(2026, 11, 9, 8, 0, 0),
        resolved_at=datetime(2026, 11, 9, 17, 0, 0),  # 540 min (vencido al cierre)
    )
    p2_resolved_eval = evaluate_sla_status(
        p2_resolved, reference_time=datetime(2026, 11, 10, 12, 0, 0)
    )
    assert p2_resolved_eval.elapsed_minutes == 540
    assert p2_resolved_eval.is_breached is True
    assert p2_resolved_eval.requires_escalation is False

    # 6b. Consistencia ante desincronización de estado cuando resolved_at no es None
    p2_resolved_desync = Incident(
        incident_id="INC-P2-DESYNC",
        title="Incidente con marca de cierre pero estado aún no actualizado",
        component="inventory-sync",
        severity="P2",
        status="INVESTIGATING",
        created_at=datetime(2026, 11, 9, 8, 0, 0),
        resolved_at=datetime(2026, 11, 9, 15, 0, 0),  # 420 min >= 360 (75%)
    )
    p2_desync_eval = evaluate_sla_status(
        p2_resolved_desync, reference_time=datetime(2026, 11, 9, 18, 0, 0)
    )
    assert p2_desync_eval.elapsed_minutes == 420
    assert p2_desync_eval.requires_escalation is False

    # 7. Acumulación de fracciones de segundo entre jornadas sin pérdida de precisión
    # Día 1 (Lun): 17:30:20 -> 18:00:00 = 29 min 40 s (1780 s)
    # Día 2 (Mar): 08:00:00 -> 08:30:30 = 30 min 30 s (1830 s)
    # Total = 3610 s -> 60 min (en lugar de 29 + 30 = 59 min)
    p2_fractional = Incident(
        incident_id="INC-P2-FRAC",
        title="Validación de truncado único de segundos",
        component="metrics-pipeline",
        severity="P2",
        status="OPEN",
        created_at=datetime(2026, 11, 9, 17, 30, 20),
    )
    p2_fractional_eval = evaluate_sla_status(
        p2_fractional, reference_time=datetime(2026, 11, 10, 8, 30, 30)
    )
    assert p2_fractional_eval.elapsed_minutes == 60

    print("Todas las pruebas deterministas de sla_calculator pasaron exitosamente.")
