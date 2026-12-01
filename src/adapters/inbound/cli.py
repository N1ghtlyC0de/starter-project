"""Adaptador primario CLI: expone triaje y resumen de activos desde la terminal."""

from dataclasses import asdict
from datetime import datetime
import json
from typing import Optional

import typer

from src.adapters.outbound.factory import build_repository
from src.application.services import IncidentService, ValidationError

app = typer.Typer()
service = IncidentService(repository=build_repository())


@app.callback()
def callback() -> None:
    """Utilidades de IncidentOps desde la terminal."""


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
            },
            ensure_ascii=False,
        )
    )


@app.command()
def summary(
    component: Optional[str] = typer.Option(None, "--component"),
    reference_time: Optional[str] = typer.Option(None, "--reference-time"),
) -> None:
    """Imprime el resumen de incidentes activos en JSON."""
    reference: Optional[datetime] = None
    if reference_time:
        try:
            reference = datetime.fromisoformat(reference_time)
        except ValueError as exc:
            typer.echo("Error: reference_time no es ISO 8601 válido.", err=True)
            raise typer.Exit(code=1) from exc

    resultado = service.get_active_incidents_summary(
        component_filter=component, reference_time=reference
    )
    typer.echo(json.dumps(asdict(resultado), ensure_ascii=False))


if __name__ == "__main__":
    app()
