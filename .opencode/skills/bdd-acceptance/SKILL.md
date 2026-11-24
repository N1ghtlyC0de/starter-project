---
name: bdd-acceptance
description: Activar al redactar escenarios en `spec.md` o pruebas de aceptación en `tests/` para aplicar BDD estilo Dan North y su trazabilidad 1:1 con pytest.
---

# Aceptación BDD (Dan North)

## 1. Redactar escenarios en `spec.md`

Usa `Given / When / Then` con una sola regla de negocio por escenario (formato de
palabras clave de todos los `spec.md` del proyecto; el contenido sigue en español de negocio):
- **Given** el contexto inicial del negocio; **When** la acción del usuario;
  **Then** el resultado observable.
- Vocabulario ubicuo del negocio: incidente, severidad, equipo recomendado,
  clave de duplicados, justificación.
- Prohibido filtrar implementación: ni clases Python (`IncidentService`,
  `SLAEvaluation`), ni tablas SQL (`incidents`, `sla_policies`), ni rutas de
  archivo ni firmas de funciones.
- Un escenario por comportamiento; sin listas de tareas ni pasos técnicos.
- Ejemplo: *Given que el triaje evalúa el impacto real, When se envía un
  reporte con la palabra «hoy», Then la severidad es `P2` y el equipo es
  `Security-IAM`.*

## 2. Mapear 1:1 a pruebas en `tests/`

- Un escenario de `spec.md` = una función `test_bdd_*` en
  `tests/test_spec_XXX_*.py`.
- El docstring nombra el escenario y su número (p. ej. `"""Escenario 1: ..."""`).
- La prueba solo prepara datos, invoca el adaptador y asevera la salida
  observable; nunca reimplementa reglas de negocio.
- Almacenamiento aislado: usar las fixtures de `tests/conftest.py`; cada
  prueba crea su propio estado (BD en memoria o directorio temporal) y no
  comparte datos con otras.
- HTTP: `TestClient` sobre `create_app()` (FastAPI); aseverar `status_code` y
  el cuerpo JSON (`422` para entradas vacías o solo espacios).
- CLI: `CliRunner` sobre `app` (Typer); aseverar `exit_code` (`0` éxito /
  `1` error) y el JSON de `stdout`.
- Paridad REST/CLI: invocar ambos adaptadores con los mismos datos en la
  misma prueba y comparar el resultado.

Verificación: `uv run pytest -v` — toda la suite en verde antes de fusionar.
