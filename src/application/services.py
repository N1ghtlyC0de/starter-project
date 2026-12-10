"""Casos de uso compartidos de IncidentOps (independientes de frameworks)."""

from dataclasses import dataclass
from datetime import datetime
import sys
import uuid
from typing import List, Optional, Tuple

from src.application.ports import (
    DuplicateDetectorPort,
    IncidentRepositoryPort,
    IncidentSemanticSearchPort,
    TriageClassifierPort,
)
from src.domain.models import (
    Incident,
    IncidentStatus,
    SimilarIncidentMatch,
    SLAEvaluation,
    SeverityLevel,
    TeamName,
    TriageResult,
)
from src.domain.sla_calculator import evaluate_sla_status, normalize_to_naive_utc
from src.domain.triage_rules import classify_incident_report


class ValidationError(Exception):
    """Datos de entrada inválidos para un caso de uso."""


class IncidentNotFoundError(Exception):
    """No existe un incidente con el identificador solicitado."""

    def __init__(self, incident_id: str) -> None:
        super().__init__(f"No existe el incidente {incident_id}.")
        self.incident_id = incident_id


class IncidentAlreadyExistsError(Exception):
    """El identificador proporcionado ya pertenece a otro incidente."""

    def __init__(self, incident_id: str) -> None:
        super().__init__(f"Ya existe el incidente {incident_id}.")
        self.incident_id = incident_id


class InvalidReferenceTimeError(ValueError):
    """El instante de referencia es anterior al registro del incidente."""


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


@dataclass(frozen=True)
class IncidentCreatedResult:
    """Resultado observable del registro de un incidente."""

    incident_id: str
    title: str
    component: str
    severity: SeverityLevel
    recommended_team: TeamName
    duplicate_group_key: str
    rationale: str
    consistency_ratio: float
    status: IncidentStatus
    created_at: datetime
    is_duplicate: bool
    duplicate_of: Optional[str]
    triage_strategy: str
    similar_incident_ids: Tuple[str, ...]


class IncidentService:
    """Orquesta triaje, registro, auditoría y resumen sin depender de adaptadores."""

    def __init__(
        self,
        repository: Optional[IncidentRepositoryPort] = None,
        semantic_store: Optional[IncidentSemanticSearchPort] = None,
        duplicate_detector: Optional[DuplicateDetectorPort] = None,
        triage_classifier: Optional[TriageClassifierPort] = None,
    ) -> None:
        self._repository = repository
        self._semantic_store = semantic_store
        self._duplicate_detector = duplicate_detector
        self._triage_classifier = triage_classifier

    def check_health(self) -> bool:
        """Verifica conectividad real del almacenamiento sin propagar errores crudos."""
        if self._repository is None:
            return False
        try:
            return bool(self._repository.check_health())
        except Exception:
            return False

    def triage_incident(self, incident_id: str, raw_text: str) -> TriageResult:
        """Clasifica un reporte validando que ambos campos tengan contenido."""
        if not incident_id.strip():
            raise ValidationError("El identificador del incidente no puede estar vacío.")
        if not raw_text.strip():
            raise ValidationError("El texto del reporte no puede estar vacío.")
        if self._triage_classifier is not None:
            return self._triage_classifier.classify(incident_id, raw_text)
        return classify_incident_report(incident_id, raw_text)

    def create_incident(
        self,
        title: str,
        raw_text: str,
        incident_id: Optional[str] = None,
        created_at: Optional[datetime] = None,
        status: IncidentStatus = "OPEN",
    ) -> IncidentCreatedResult:
        """Registra un incidente reutilizando el triaje y detectando duplicados abiertos."""
        if self._repository is None:
            raise RuntimeError("El registro de incidentes requiere un repositorio.")
        if not title.strip():
            raise ValidationError("El título del incidente no puede estar vacío.")

        provided_id = incident_id.strip() if incident_id else ""
        effective_id = provided_id or f"INC-{uuid.uuid4().hex[:8].upper()}"
        if provided_id and self._repository.get_incident(effective_id) is not None:
            raise IncidentAlreadyExistsError(effective_id)

        triage = self.triage_incident(effective_id, raw_text)
        registered_at = (
            normalize_to_naive_utc(created_at) if created_at else datetime.now()
        )
        duplicate_of: Optional[str] = None
        if self._duplicate_detector is not None:
            detection = self._duplicate_detector.detect_open_duplicates(
                incident_id=effective_id,
                title=title,
                raw_text=raw_text,
                duplicate_group_key=triage.duplicate_group_key,
            )
            if detection.is_duplicate and detection.duplicate_of:
                duplicate_of = detection.duplicate_of[0]
        else:
            duplicates = self._repository.find_open_duplicates(
                triage.duplicate_group_key, exclude_incident_id=effective_id
            )
            if duplicates:
                oldest = min(
                    duplicates,
                    key=lambda item: (
                        normalize_to_naive_utc(item.created_at),
                        item.incident_id,
                    ),
                )
                duplicate_of = oldest.incident_id

        incident = Incident(
            incident_id=effective_id,
            title=title,
            component=triage.component,
            severity=triage.severity,
            status=status,
            created_at=registered_at,
            recommended_team=triage.recommended_team,
            duplicate_group_key=triage.duplicate_group_key,
        )
        self._repository.save_incident(
            incident, duplicate_group_key=triage.duplicate_group_key
        )
        self._index_incident(incident, raw_text)

        return IncidentCreatedResult(
            incident_id=incident.incident_id,
            title=incident.title,
            component=incident.component,
            severity=incident.severity,
            recommended_team=triage.recommended_team,
            duplicate_group_key=triage.duplicate_group_key,
            rationale=triage.rationale,
            consistency_ratio=triage.consistency_ratio,
            status=incident.status,
            created_at=incident.created_at,
            is_duplicate=duplicate_of is not None,
            duplicate_of=duplicate_of,
            triage_strategy=triage.strategy,
            similar_incident_ids=triage.similar_incident_ids,
        )

    def _index_incident(self, incident: Incident, raw_text: str) -> None:
        """Indexa el incidente en el almacén semántico sin abortar ante fallos."""
        if self._semantic_store is None:
            return
        try:
            self._semantic_store.index_incident(
                incident_id=incident.incident_id,
                title=incident.title,
                raw_text=raw_text,
                component=incident.component,
                status=incident.status,
            )
        except Exception as exc:  # noqa: BLE001 — indexar es best-effort, no crítico.
            print(
                f"[services] fallo al indexar {incident.incident_id}: {exc!r}",
                file=sys.stderr,
            )

    def search_similar_incidents(
        self,
        query_text: str,
        limit: int = 5,
        only_open: bool = True,
    ) -> List[SimilarIncidentMatch]:
        """Busca incidentes semánticamente similares a un texto de consulta."""
        if self._semantic_store is None:
            raise RuntimeError(
                "La búsqueda semántica requiere un almacén vectorial configurado."
            )
        if not query_text.strip():
            raise ValidationError("El texto de consulta no puede estar vacío.")
        if limit <= 0:
            raise ValidationError("El límite debe ser un entero positivo.")
        return self._semantic_store.search_similar(
            query_text, limit=limit, only_open=only_open
        )

    def evaluate_incident_sla(
        self, incident_id: str, reference_time: Optional[datetime] = None
    ) -> SLAEvaluation:
        """Evalúa el SLA de un incidente registrado en el instante indicado."""
        if self._repository is None:
            raise RuntimeError("La auditoría de SLA requiere un repositorio.")
        incident = self._repository.get_incident(incident_id)
        if incident is None:
            raise IncidentNotFoundError(incident_id)

        reference = normalize_to_naive_utc(reference_time or datetime.now())
        if reference < normalize_to_naive_utc(incident.created_at):
            raise InvalidReferenceTimeError(
                "El tiempo de referencia no puede ser anterior a la creación."
            )
        return evaluate_sla_status(incident, reference_time=reference)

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
