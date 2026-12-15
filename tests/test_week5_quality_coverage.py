"""Cobertura real de casos borde del núcleo de negocio (Semana 5, Bloque 3).

TDD guiado por contratos (skill `qa-test-auditor`): casos borde reales sobre
`src/domain/sla_calculator.py`, `src/domain/triage_rules.py` y
`src/application/services.py`, con aserciones de negocio no triviales (fallarían si
se invierte la regla que protegen). 100 % offline: sin red, Docker ni LLM real.
"""

from datetime import datetime, timezone

import pytest

from src.application.services import (
    IncidentAlreadyExistsError,
    IncidentNotFoundError,
    IncidentService,
    InvalidReferenceTimeError,
    ValidationError,
)
from src.adapters.outbound.sqlite_repository import SQLiteIncidentRepository
from src.domain.models import Incident, SimilarIncidentMatch
from src.domain.sla_calculator import (
    evaluate_sla_status,
    get_sla_rule_for_severity,
    normalize_to_naive_utc,
)
from src.domain.triage_rules import classify_incident_report


def _incident(
    severity: str,
    created_at: datetime,
    status: str = "OPEN",
    resolved_at: datetime | None = None,
    incident_id: str = "INC-X",
) -> Incident:
    return Incident(
        incident_id=incident_id,
        title="t",
        component="payments-gateway",
        severity=severity,  # type: ignore[arg-type]
        status=status,  # type: ignore[arg-type]
        created_at=created_at,
        resolved_at=resolved_at,
    )


# =============================================================================
# sla_calculator.py — 24/7 (P0/P1) vs horario hábil (P2/P3)
# =============================================================================


def test_sla_rule_lookup_and_invalid_severity() -> None:
    assert get_sla_rule_for_severity("P0").max_resolution_minutes == 60
    assert get_sla_rule_for_severity("P2").operates_24x7 is False
    with pytest.raises(ValueError):
        get_sla_rule_for_severity("P9")  # type: ignore[arg-type]


def test_p0_counts_continuous_time_including_weekend() -> None:
    """P0 opera 24/7: cuenta minutos continuos incluso en sábado."""
    incident = _incident("P0", datetime(2026, 11, 7, 2, 0, 0))  # sábado
    ev = evaluate_sla_status(incident, reference_time=datetime(2026, 11, 7, 2, 45, 0))
    assert ev.elapsed_minutes == 45
    assert ev.is_breached is False
    assert ev.requires_escalation is True  # 45 >= int(60 * 0.75) == 45


def test_p0_breached_when_elapsed_exceeds_budget() -> None:
    incident = _incident("P0", datetime(2026, 11, 7, 2, 0, 0))
    ev = evaluate_sla_status(incident, reference_time=datetime(2026, 11, 7, 3, 5, 0))
    assert ev.elapsed_minutes == 65
    assert ev.is_breached is True
    assert ev.remaining_minutes == -5


def test_p2_business_hours_skip_weekend_and_night() -> None:
    """P2 opera L-V 08:00-18:00: no cuenta noche ni fin de semana."""
    # Creado viernes 17:00, evaluado lunes 09:00: 1h del viernes + 1h del lunes = 120.
    incident = _incident("P2", datetime(2026, 11, 6, 17, 0, 0))  # viernes
    ev = evaluate_sla_status(incident, reference_time=datetime(2026, 11, 9, 9, 0, 0))
    assert ev.elapsed_minutes == 120
    assert ev.is_breached is False


def test_p2_before_business_hours_counts_zero() -> None:
    """Tiempo fuera del horario hábil no suma minutos (06:00-07:30 sábado/domingo)."""
    incident = _incident("P3", datetime(2026, 11, 7, 6, 0, 0))  # sábado madrugada
    ev = evaluate_sla_status(incident, reference_time=datetime(2026, 11, 8, 7, 30, 0))
    assert ev.elapsed_minutes == 0


def test_resolved_incident_uses_resolved_at_and_no_escalation() -> None:
    """Un incidente resuelto nunca requiere escalamiento preventivo."""
    incident = _incident(
        "P0",
        datetime(2026, 11, 7, 2, 0, 0),
        status="RESOLVED",
        resolved_at=datetime(2026, 11, 7, 2, 50, 0),
    )
    ev = evaluate_sla_status(incident, reference_time=datetime(2026, 11, 7, 10, 0, 0))
    assert ev.elapsed_minutes == 50  # usa resolved_at, no reference_time
    assert ev.requires_escalation is False


def test_reference_before_creation_raises() -> None:
    incident = _incident("P0", datetime(2026, 11, 7, 10, 0, 0))
    with pytest.raises(ValueError):
        evaluate_sla_status(incident, reference_time=datetime(2026, 11, 7, 9, 0, 0))


def test_normalize_aware_and_naive_datetimes() -> None:
    aware = datetime(2026, 11, 7, 12, 0, 0, tzinfo=timezone.utc)
    naive = datetime(2026, 11, 7, 12, 0, 0)
    assert normalize_to_naive_utc(aware) == naive
    assert normalize_to_naive_utc(naive) == naive


def test_sla_evaluation_normalizes_mixed_awareness() -> None:
    """created_at aware y reference naive se comparan sin error de tz."""
    incident = _incident("P1", datetime(2026, 11, 7, 2, 0, 0, tzinfo=timezone.utc))
    ev = evaluate_sla_status(incident, reference_time=datetime(2026, 11, 7, 3, 0, 0))
    assert ev.elapsed_minutes == 60


# =============================================================================
# triage_rules.py — todas las rutas de precedencia
# =============================================================================


def test_triage_cosmetic_ui_is_p3() -> None:
    r = classify_incident_report("I", "Cambiar el color del boton exportar a verde")
    assert r.severity == "P3"
    assert r.component == "frontend-ui"
    assert r.duplicate_group_key == "frontend-ui:cosmetic-ui-change"


def test_triage_cross_tenant_exposure_is_p0_security() -> None:
    r = classify_incident_report(
        "I",
        "Un cliente puede visualizar facturas pertenecientes a otra organizacion "
        "alterando company_id en la URL del PDF.",
    )
    assert r.severity == "P0"
    assert r.recommended_team == "Security-IAM"
    assert "cross-tenant-data-exposure" in r.duplicate_group_key


def test_triage_payments_502_global_outage_is_p0() -> None:
    r = classify_incident_report(
        "I", "Todas las transacciones de pagos con tarjeta devuelven error 502."
    )
    assert r.severity == "P0"
    assert r.component == "payments-gateway"
    assert r.duplicate_group_key == "payments-gateway:http-502"


def test_triage_db_pool_saturation_is_p1() -> None:
    r = classify_incident_report(
        "I", "PostgreSQL primario al 94% de conexiones con timeouts en el pool."
    )
    assert r.severity == "P1"
    assert r.recommended_team == "Data-DBA"


def test_triage_db_saturation_keyword_without_percentage() -> None:
    r = classify_incident_report(
        "I", "Saturacion del pool de conexiones en la base de datos primaria."
    )
    assert r.severity == "P1"
    assert r.component == "database-cluster"


def test_triage_account_lockout_individual_is_p2() -> None:
    r = classify_incident_report(
        "I", "Mi cuenta quedo bloqueada tras varios intentos fallidos de login."
    )
    assert r.severity == "P2"
    assert r.duplicate_group_key == "auth-identity:account-lockout"


def test_triage_global_auth_lockout_is_not_p2_account_rule() -> None:
    """Un bloqueo global (nadie puede entrar) no cae en la regla de cuenta individual."""
    r = classify_incident_report(
        "I", "Nadie puede iniciar sesion; todos los usuarios estan bloqueados."
    )
    assert r.duplicate_group_key != "auth-identity:account-lockout"


def test_triage_slow_export_without_volume_is_p2() -> None:
    r = classify_incident_report(
        "I", "La descarga de la exportacion CSV tarda y va lenta."
    )
    assert r.severity == "P2"
    assert r.duplicate_group_key == "reporting-api:slow-export"


def test_triage_slow_large_dataset_is_p2() -> None:
    r = classify_incident_report(
        "I", "El dashboard de reportes va lento con mas de 10.000 registros."
    )
    assert r.severity == "P2"
    assert r.duplicate_group_key == "reporting-api:slow-large-dataset"


def test_triage_cert_expiry_is_p3() -> None:
    r = classify_incident_report(
        "I", "Rotacion programada del certificado TLS en staging."
    )
    assert r.severity == "P3"
    assert r.component == "infra-certificates"
    assert r.recommended_team == "Platform-SRE"


def test_triage_no_match_defaults_to_p3_platform() -> None:
    r = classify_incident_report("I", "Comentario sin impacto operativo conocido.")
    assert r.severity == "P3"
    assert r.recommended_team == "Platform-SRE"
    assert r.duplicate_group_key == ""


# =============================================================================
# services.py — validaciones, errores y ramas
# =============================================================================


def test_service_without_repository_raises_runtime_errors() -> None:
    svc = IncidentService()
    assert svc.check_health() is False
    with pytest.raises(RuntimeError):
        svc.create_incident(title="t", raw_text="x")
    with pytest.raises(RuntimeError):
        svc.evaluate_incident_sla("INC-1")
    with pytest.raises(RuntimeError):
        svc.get_active_incidents_summary()
    with pytest.raises(RuntimeError):
        svc.search_similar_incidents("q")


def test_service_triage_validation_errors() -> None:
    svc = IncidentService()
    with pytest.raises(ValidationError):
        svc.triage_incident("   ", "texto")
    with pytest.raises(ValidationError):
        svc.triage_incident("INC-1", "   ")


def test_service_create_validation_and_duplicate_detection() -> None:
    repo = SQLiteIncidentRepository()
    svc = IncidentService(repository=repo)

    with pytest.raises(ValidationError):
        svc.create_incident(title="   ", raw_text="texto")

    first = svc.create_incident(
        title="Caída pagos",
        raw_text="Todas las transacciones de pagos devuelven error 502.",
        incident_id="INC-A",
        created_at=datetime(2026, 11, 9, 8, 0, 0),
    )
    assert first.is_duplicate is False
    assert first.duplicate_of is None

    second = svc.create_incident(
        title="Otra caída pagos",
        raw_text="Todas las transacciones de pagos devuelven error 502.",
        created_at=datetime(2026, 11, 9, 8, 15, 0),
    )
    assert second.is_duplicate is True
    assert second.duplicate_of == "INC-A"

    with pytest.raises(IncidentAlreadyExistsError):
        svc.create_incident(title="Colisión", raw_text="texto", incident_id="INC-A")


def test_service_evaluate_sla_not_found_and_invalid_reference() -> None:
    repo = SQLiteIncidentRepository()
    svc = IncidentService(repository=repo)
    with pytest.raises(IncidentNotFoundError):
        svc.evaluate_incident_sla("INC-NOPE")

    repo.save_incident(
        _incident("P2", datetime(2026, 11, 6, 17, 0, 0), incident_id="INC-P2")
    )
    with pytest.raises(InvalidReferenceTimeError):
        svc.evaluate_incident_sla("INC-P2", reference_time=datetime(2026, 11, 6, 16, 0, 0))

    ok = svc.evaluate_incident_sla("INC-P2", reference_time=datetime(2026, 11, 9, 9, 0, 0))
    assert ok.severity == "P2"


def test_service_summary_counts_breaches_and_filters_component() -> None:
    repo = SQLiteIncidentRepository()
    svc = IncidentService(repository=repo)
    repo.save_incident(
        _incident("P0", datetime(2026, 11, 9, 9, 0, 0), incident_id="INC-ACT")
    )
    summary = svc.get_active_incidents_summary(
        reference_time=datetime(2026, 11, 9, 12, 0, 0)
    )
    assert summary.total_active == 1
    assert summary.breached_count == 1  # P0 a +180min supera 60min

    empty = svc.get_active_incidents_summary(
        component_filter="frontend-ui",
        reference_time=datetime(2026, 11, 9, 12, 0, 0),
    )
    assert empty.total_active == 0


class _Store:
    """Almacén semántico en memoria para ejercitar search e indexación."""

    def __init__(self) -> None:
        self.indexed: list[str] = []

    def index_incident(self, incident_id, title, raw_text, component, status) -> None:
        self.indexed.append(incident_id)

    def search_similar(self, query_text, limit=5, only_open=True, **kwargs):
        return [
            SimilarIncidentMatch(
                incident_id="INC-A",
                title="t",
                component="payments-gateway",
                status="OPEN",
                similarity_score=0.9,
                snippet="s",
            )
        ]


def test_service_search_similar_validation_and_results() -> None:
    repo = SQLiteIncidentRepository()
    store = _Store()
    svc = IncidentService(repository=repo, semantic_store=store)

    with pytest.raises(ValidationError):
        svc.search_similar_incidents("   ")
    with pytest.raises(ValidationError):
        svc.search_similar_incidents("q", limit=0)

    results = svc.search_similar_incidents("pagos 502", limit=5)
    assert len(results) == 1
    assert results[0].incident_id == "INC-A"


def test_service_indexes_on_create_when_store_present() -> None:
    repo = SQLiteIncidentRepository()
    store = _Store()
    svc = IncidentService(repository=repo, semantic_store=store)
    svc.create_incident(
        title="Caída pagos",
        raw_text="Todas las transacciones de pagos devuelven error 502.",
        incident_id="INC-IDX",
        created_at=datetime(2026, 11, 9, 8, 0, 0),
    )
    assert "INC-IDX" in store.indexed
