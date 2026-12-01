---
name: adr-writer
description: Activar al redactar o revisar un ADR en `docs/adr/`; aplica MADR con una sola decisión estructural y opciones reales.
---

# ADR Writer (MADR)

Se activa al crear o revisar `docs/adr/NNN-*.md`. Produce una decisión auditable,
breve y compatible con la Constitución; no genera requisitos ni tareas.

## 1. Plantilla y registro
- Reutiliza `docs/adr/000-template.md`: cabecera (Estado, Fecha, Autor(es),
  Reemplaza a) y las cuatro secciones numeradas, sin inventar estructura nueva.
- Registro append-only: crea un ADR nuevo; no reescribas el cuerpo de un ADR
  aceptado. Para marcar una sustitución, edita solo su cabecera.
- Numera consecutivamente (`004`, `005`, ...) y usa fecha ISO 8601.

## 2. Una sola decisión por ADR
- Un ADR documenta **una** decisión estructural difícil de revertir. Si aparecen
  dos, sepáralas en dos ADRs.
- El contexto explica el problema, las restricciones vigentes y por qué cambiar
  la decisión sería costoso.

## 3. Opciones reales
- Documenta al menos **2 opciones arquitectónicas reales** y aplicables; cada una
  con ventajas y desventajas auténticas. Prohíbense los *strawmen* (opciones de
  relleno creadas para perder).
- La decisión elige una opción y la justifica con las restricciones del contexto,
  no con preferencias personales.

## 4. Diagramas y límites de contenido
- Mermaid es opcional y **solo estructural**: capas, componentes o topología.
  Prohibidos los diagramas de flujo `if/else` o algorítmicos.
- No dupliques escenarios `Given/When/Then` de `spec.md` ni tareas o IDs de
  `plan.md`/`tasks.md`. El ADR decide; la spec acepta; el plan ejecuta.

## 5. Verificación
- Una decisión, ≥2 opciones reales, sin TODOs, sin BDD ni tareas copiadas.
- Si sustituye a otro ADR, actualiza su cabecera y el campo `Reemplaza a`.
