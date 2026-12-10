"""Adaptador primario CLI: expone triaje y resumen de activos desde la terminal."""

from dataclasses import asdict
from datetime import datetime
import json
from typing import Optional

import typer

from src.adapters.outbound.factory import create_incident_service
from src.application.services import (
    IncidentAlreadyExistsError,
    IncidentNotFoundError,
    InvalidReferenceTimeError,
    ValidationError,
)

app = typer.Typer()
service = create_incident_service()


@app.callback()
def callback() -> None:
    """Utilidades de IncidentOps desde la terminal."""


@app.command()
def health() -> None:
    """Verifica la salud operativa y conectividad de la base de datos."""
    if service.check_health():
        typer.echo(
            json.dumps({"status": "ok", "database": "connected"}, ensure_ascii=False)
        )
        return
    typer.echo(
        json.dumps({"status": "error", "database": "unavailable"}, ensure_ascii=False)
    )
    raise typer.Exit(code=1)


@app.command()
def triage(
    incident_id: str = typer.Option(..., "--incident-id"),
    raw_text: str = typer.Option(..., "--raw-text"),
) -> None:
    """Clasifica un reporte e imprime el resultado en JSON."""
    try:
        resultado = service.triage_incident(incident_id, raw_text)
    except ValidationError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(
        json.dumps(
            {
                "incident_id": resultado.incident_id,
                "severity": resultado.severity,
                "component": resultado.component,
                "recommended_team": resultado.recommended_team,
                "duplicate_group_key": resultado.duplicate_group_key,
                "rationale": resultado.rationale,
                "consistency_ratio": resultado.consistency_ratio,
                "strategy": resultado.strategy,
                "similar_incident_ids": list(resultado.similar_incident_ids),
            },
            ensure_ascii=False,
        )
    )


def _json_default(value: object) -> object:
    """Serializa fechas en ISO 8601 para igualar la salida de la API."""
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)


def _parse_iso(value: Optional[str], flag: str) -> Optional[datetime]:
    """Convierte una opción ISO 8601 o informa del error con código 1."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError as exc:
        typer.echo(f"Error: {flag} no es ISO 8601 válido.", err=True)
        raise typer.Exit(code=1) from exc


@app.command()
def summary(
    component: Optional[str] = typer.Option(None, "--component"),
    reference_time: Optional[str] = typer.Option(None, "--reference-time"),
) -> None:
    """Imprime el resumen de incidentes activos en JSON."""
    resultado = service.get_active_incidents_summary(
        component_filter=component,
        reference_time=_parse_iso(reference_time, "--reference-time"),
    )
    typer.echo(json.dumps(asdict(resultado), ensure_ascii=False))


@app.command()
def create(
    title: str = typer.Option(..., "--title"),
    raw_text: str = typer.Option(..., "--raw-text"),
    incident_id: Optional[str] = typer.Option(None, "--incident-id"),
    created_at: Optional[str] = typer.Option(None, "--created-at"),
) -> None:
    """Registra un incidente e imprime el resultado en JSON."""
    try:
        resultado = service.create_incident(
            title=title,
            raw_text=raw_text,
            incident_id=incident_id,
            created_at=_parse_iso(created_at, "--created-at"),
        )
    except (ValidationError, IncidentAlreadyExistsError) as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(json.dumps(asdict(resultado), default=_json_default, ensure_ascii=False))


@app.command()
def sla(
    incident_id: str = typer.Option(..., "--incident-id"),
    reference_time: Optional[str] = typer.Option(None, "--reference-time"),
) -> None:
    """Audita el SLA de un incidente e imprime el resultado en JSON."""
    try:
        resultado = service.evaluate_incident_sla(
            incident_id,
            reference_time=_parse_iso(reference_time, "--reference-time"),
        )
    except (IncidentNotFoundError, InvalidReferenceTimeError) as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(json.dumps(asdict(resultado), default=_json_default, ensure_ascii=False))


if __name__ == "__main__":
    app()
