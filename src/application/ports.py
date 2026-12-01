"""Puertos secundarios de IncidentOps (ADR-003, arquitectura hexagonal)."""

from typing import List, Optional, Protocol, runtime_checkable

from src.domain.models import Incident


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
