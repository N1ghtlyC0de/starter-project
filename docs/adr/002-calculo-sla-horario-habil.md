# ADR-002: Cálculo Determinista de SLA en Horario Hábil y Persistencia de Escalamiento

- **Estado**: Aceptado
- **Fecha**: 2026-11-17
- **Autor(es)**: Equipo de Arquitectura & SRE — IncidentOps
- **Componentes Afectados**: `src/sla_calculator.py`

---

## 1. Contexto y Problema

El motor determinista de evaluación de SLA de IncidentOps (`evaluate_sla_status` en `src/sla_calculator.py`) calcula actualmente el tiempo transcurrido mediante una resta continua de calendario (`(end_time - incident.created_at).total_seconds() // 60`) para todos los niveles de severidad. Este comportamiento presenta dos defectos críticos en producción:

1. **Incumplimiento de la política de horario hábil (`operates_24x7=False`):** De acuerdo con `SLA_POLICY_TABLE`, únicamente los incidentes críticos `P0` (60 min) y `P1` (240 min) operan bajo un esquema continuo 24/7. Los incidentes `P2` (480 min) y `P3` (1440 min) tienen `operates_24x7=False` y deben contabilizar exclusivamente los minutos transcurridos dentro del horario laboral (lunes a viernes, de `08:00:00` a `18:00:00`). Contar noches y fines de semana genera falsos incumplimientos masivos (`is_breached=True`) cada lunes por la mañana.
2. **Apagado prematuro de `requires_escalation` y desincronización de cierre:** La expresión original `incident.status != "RESOLVED" and not is_breached and elapsed_minutes >= escalation_limit` desactiva `requires_escalation` exactamente en el instante en que el incidente supera el 100 % de su SLA (`is_breached=True`), ocultando incidentes abiertos y vencidos de las colas de escalamiento operativo. Adicionalmente, mientras `end_time` congela el reloj usando `incident.resolved_at or reference_time`, la bandera `requires_escalation` solo comprobaba `incident.status != "RESOLVED"`, exponiendo falsos escalamientos si existe desincronización entre `resolved_at` y `status`.

### Restricciones del Sistema
- **Cero dependencias externas:** Solo se permite la librería estándar de Python (`datetime`, `time`, `timedelta`, `typing`).
- **Contratos públicos inmutables:** Deben mantenerse intactas las firmas de `SLA_POLICY_TABLE`, `get_sla_rule_for_severity` y `evaluate_sla_status`, sin modificar `src/models.py`.
- **Determinismo y pureza:** El motor debe ser una función pura sin efectos secundarios ni lecturas del reloj del sistema (`datetime.now()`).

---

## 2. Alternativas Evaluadas

| Alternativa | Descripción | Ventajas | Desventajas |
| :--- | :--- | :--- | :--- |
| **Opción 1: Iteración diaria por intersección de intervalos $O(D)$ [Elegida]** | Recorrer cada fecha calendario desde `created_at.date()` hasta `end_time.date()` en pasos de 1 día, acumulando los segundos de intersección `[max(created_at, 08:00), min(end_time, 18:00)]` cuando `weekday() < 5`. | Lógica uniforme sin bifurcaciones entre casos intra-día y multi-día; alta legibilidad; elimina errores *off-by-one* en bordes de fin de semana; tiempo de ejecución despreciable (~1–5 $\mu\text{s}$ para ventanas operativas típicas). | Complejidad lineal respecto al número de días calendario $D$ entre creación y cierre. |
| **Opción 2: Cálculo aritmético cerrado por semanas $O(1)$** | Calcular semanas completas mediante división entera (`days // 7 * 3000` min) y resolver aritméticamente los días residuales y fracciones de inicio/fin. | Complejidad temporal constante $O(1)$ independiente de la duración del incidente. | Alta complejidad cognitiva; requiere múltiples ramas condicionales según si `created_at` y `end_time` caen antes, dentro o después de la jornada laboral o en fin de semana; alto riesgo de errores *off-by-one*. |
| **Opción 3: Objeto de dominio `BusinessCalendar` inyectable** | Extraer reglas de calendario, jornadas y feriados a una clase de dominio `BusinessCalendar` inyectada en `evaluate_sla_status`. | Facilita configuraciones multi-región o calendarios de feriados personalizados a futuro. | Rompe o sobrecarga el contrato actual de `evaluate_sla_status(incident, reference_time)` y añade sobre-ingeniería innecesaria para la política estática actual. |

*Nota de diseño:* También se descartó descomponer el intervalo en "día inicial + días intermedios completos + día final", ya que obliga a bifurcar cuando `created_at.date() == end_time.date()` y duplica la lógica de acotamiento horario.

---

## 3. Decisión Arquitectónica

Se aprueba la **Opción 1 (Iteración diaria por intersección de intervalos $O(D)$)** junto con la corrección de la regla de escalamiento preventivo y cierre:

1. **Definición formal de la ventana hábil:**
   - Días hábiles: lunes (`weekday() == 0`) a viernes (`weekday() == 4`), filtrados mediante `current_date.weekday() < 5`. Sábados (`5`) y domingos (`6`) aportan `0` minutos.
   - Jornada laboral diaria: `08:00:00` a `18:00:00` (`600` minutos hábiles por jornada completa).
2. **Intersección y truncado único en segundos:**
   - Para cada día hábil comprendido en `[created_at.date(), end_time.date()]`, se definen los límites `window_start = datetime.combine(current_date, time(8, 0))` y `window_end = datetime.combine(current_date, time(18, 0))`.
   - La intersección efectiva es `effective_start = max(created_at, window_start)` y `effective_end = min(end_time, window_end)`. Si `effective_end > effective_start`, se suman `(effective_end - effective_start).total_seconds()`.
   - Los segundos se acumulan a través de todas las jornadas y se aplica `int(total_business_seconds // 60)` **una sola vez al final**. Esto evita pérdida acumulada de fracciones de minuto entre días distintos y mantiene paridad exacta con el cálculo 24/7.
3. **Persistencia de `requires_escalation` y consistencia con `resolved_at`:**
   - Se elimina `and not is_breached` de la condición de escalamiento para que todo incidente abierto que haya alcanzado o superado el `75 %` (`escalation_threshold_ratio`) mantenga `requires_escalation=True` incluso después de vencer su SLA.
   - Se exige explícitamente `incident.status != "RESOLVED" and incident.resolved_at is None` para garantizar que ningún incidente cerrado emita alertas de escalamiento ante desincronizaciones de estado.

```mermaid
flowchart TD
    A["evaluate_sla_status(incident, reference_time)"] --> B["Obtener SLARule y end_time = resolved_at or reference_time"]
    B --> C{"end_time < created_at?"}
    C -- "Sí" --> D["Lanzar ValueError"]
    C -- "No" --> E{"rule.operates_24x7?"}
    E -- "True (P0, P1)" --> F["delta_seconds = (end_time - created_at).total_seconds()<br/>elapsed_minutes = int(delta_seconds // 60)"]
    E -- "False (P2, P3)" --> G["_calculate_business_minutes(created_at, end_time)<br/>Iterar días O(D), intersectar L-V 08:00-18:00 en segundos"]
    F --> H["remaining_minutes = max_resolution - elapsed_minutes<br/>is_breached = elapsed_minutes > max_resolution"]
    G --> H
    H --> I{"status != RESOLVED<br/>AND resolved_at is None<br/>AND elapsed >= 75%?"}
    I -- "Sí" --> J["requires_escalation = True"]
    I -- "No" --> K["requires_escalation = False"]
    J --> L["Retornar SLAEvaluation"]
    K --> L