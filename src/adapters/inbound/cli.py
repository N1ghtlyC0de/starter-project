"""Adaptador primario CLI: expone el triaje desde la terminal."""

import json

import typer

from src.application.services import IncidentService, ValidationError

app = typer.Typer()
service = IncidentService()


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


if __name__ == "__main__":
    app()
