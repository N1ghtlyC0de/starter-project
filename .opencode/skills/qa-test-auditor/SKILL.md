---
name: qa-test-auditor
description: Activar al escribir o auditar pruebas; aplica TDD guiado por contratos, exige cobertura real sobre dominio y aplicación, y detecta "pruebas engañosas" (Reward Hacking).
---

# QA Test Auditor (TDD guiado por contratos, anti-Reward Hacking)

Se activa al diseñar, generar o revisar pruebas. Garantiza que la cobertura mida
comportamiento real de negocio, no métricas infladas.

## 1. TDD guiado por contratos
- Escribe primero los casos borde en fase **RED** a partir de la especificación o el
  contrato (firmas, invariantes, reglas de negocio), antes de tocar la
  implementación.
- Cada prueba nombra el comportamiento que protege; evita pruebas sin aserción de
  negocio.

## 2. Auditar contra 4 señales de "prueba engañosa" (Reward Hacking)
Revisa explícitamente y rechaza:
- **(a) Aserciones vacías o triviales**: `assert res is not None`, `assert True`,
  comprobaciones de tipo sin validar el valor de negocio.
- **(b) Mocks que reemplazan la lógica bajo prueba**: *mockear* la función que se
  quiere verificar (el test pasa aunque la lógica esté rota). Los dobles valen solo
  para fronteras externas (red, BD, LLM), nunca para el código evaluado.
- **(c) Ausencia de casos límite/inválidos**: faltan fronteras (vacío, cero,
  negativo, límites exactos), entradas inválidas y rutas de error.
- **(d) Pruebas que pasarían al invertir una condición de negocio**: si cambiar
  `>=` por `>` o `P0` por `P3` no rompe ninguna prueba, la prueba no protege la
  regla. Verifica con mutación mental cada invariante crítico.

## 3. Cobertura real (>= 80 %) sobre dominio y aplicación
- Exige `>= 80 %` en `src/domain/` y `src/application/` medido con `pytest-cov`.
- La cobertura es necesaria pero NO suficiente: un alto porcentaje con aserciones
  débiles sigue siendo cobertura falsa. Prioriza ramas de negocio reales
  (horario hábil vs. 24/7, umbrales de escalamiento, vocabularios cerrados, rutas
  de error tipadas) sobre líneas triviales.
- No infles la cobertura con ejecución de código sin aserciones significativas.

## 4. Verificación
- Cada prueba tiene una aserción de negocio no trivial y un nombre descriptivo.
- Hay casos límite e inválidos, no solo el camino feliz.
- Ningún doble sustituye la lógica evaluada.
- La cobertura de dominio + aplicación es `>= 80 %` con aserciones que fallarían si
  se rompe la regla que protegen.
