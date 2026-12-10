"""Puertos secundarios de IncidentOps (ADR-003, arquitectura hexagonal)."""

from typing import List, Optional, Protocol, runtime_checkable

from src.domain.models import (
    DuplicateDetectionResult,
    Incident,
    IncidentStatus,
    SimilarIncidentMatch,
    TriageResult,
)


@runtime_checkable
class IncidentRepositoryPort(Protocol):
    """Contrato de persistencia implementado por los adaptadores outbound."""

    def save_incident(
        self, incident: Incident, duplicate_group_key: Optional[str] = None
    ) -> None:
        """Persiste o reemplaza un incidente."""
        ...

    def get_incident(self, incident_id: str) -> Optional[Incident]:
        """Devuelve el incidente con ese identificador, o None si no existe."""
        ...

    def find_open_duplicates(
        self, duplicate_group_key: str, exclude_incident_id: Optional[str] = None
    ) -> List[Incident]:
        """Devuelve los incidentes abiertos con la misma clave de duplicados."""
        ...

    def list_active_incidents(
        self, component_filter: Optional[str] = None
    ) -> List[Incident]:
        """Devuelve incidentes OPEN/IN_PROGRESS, opcionalmente filtrados por componente."""
        ...

    def check_health(self) -> bool:
        """Indica si el almacenamiento responde."""
        ...


@runtime_checkable
class IncidentSemanticSearchPort(Protocol):
    """Contrato de indexación y búsqueda semántica de incidentes (ADR-004)."""

    def index_incident(
        self,
        incident_id: str,
        title: str,
        raw_text: str,
        component: str,
        status: IncidentStatus,
    ) -> None:
        """Indexa (o reemplaza) el embedding de un incidente para búsqueda semántica."""
        ...

    def search_similar(
        self,
        query_text: str,
        limit: int = 5,
        only_open: bool = True,
        exclude_incident_id: Optional[str] = None,
        min_similarity: float = 0.45,
    ) -> List[SimilarIncidentMatch]:
        """Devuelve los incidentes semánticamente más parecidos al texto de consulta."""
        ...


@runtime_checkable
class TriageClassifierPort(Protocol):
    """Contrato de clasificación de triaje (ADR-005).

    Implementado por el motor determinista (`RuleBasedTriageClassifier`) y por el
    agente `LangGraphTriageAgent`; ambos viven en `src/adapters/outbound/`. El
    dominio permanece puro y es la línea base/fallback de este puerto.
    """

    def classify(self, incident_id: str, raw_text: str) -> TriageResult:
        """Clasifica un reporte y devuelve el resultado estructurado de triaje."""
        ...


@runtime_checkable
class DuplicateDetectorPort(Protocol):
    """Contrato de detección de duplicados abiertos para un incidente nuevo."""

    def detect_open_duplicates(
        self,
        incident_id: str,
        title: str,
        raw_text: str,
        duplicate_group_key: str,
    ) -> DuplicateDetectionResult:
        """Decide si el incidente es duplicado de otro abierto y lo justifica."""
        ...
