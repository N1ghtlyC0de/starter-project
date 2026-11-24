# Bitácora de Ingeniería de Prompts y Contexto — Semana 1 (`CONTEXT_LOG.md`)

**Estudiante(s)**: `Pablo Esteban Olaya Arias`  
**Fecha**: `2026-11-17`  
**Modelos / Asistentes Utilizados**: `Gemini 3.5 Flash | Gemini 4 Hydrogen`

---

## 1. De Prompts Pobres a Técnicas Clásicas de *Prompt Engineering* (Reto 1: `src/triage_rules.py`)

### 1.1 Diagnóstico de un Prompt Pobre y Ambiguo
Analiza el siguiente prompt deficiente para el Reto 1:
> *"El archivo `triage_rules.py` funciona mal con algunos tickets del JSON. Agrégale el equipo recomendado y una clave para duplicados, y no pongas P0 cuando no sea urgente."*

Documenta al menos **3 modos de fallo o ambigüedades** de este prompt (p. ej., ausencia de contexto de dominio, restricciones negativas difusas, falta de enumeración de equipos válidos o ausencia de ejemplos canónicos):
1. **Ausencia de contexto de dominio:**  
  El prompt no explica la política de SLA (P0 = 60 min con guardia 24/7 ... P3 = 1440 min en horario hábil) ni por qué una clasificación de severidad `P0` resulta costosa. También le hace falta señalar por qué clasificar los tickets `INC-1002` e `INC-1009` como `P0`, e `INC-1007` como `P3`, se considera un error. Por último, el prompt no incluye código, lo que impide que el chat tenga visibilidad del repositorio.

    * ***Modo de fallo:*** el modelo adivina las reglas de negocio y no generaliza a casos borde.  
    * ***Corrección:*** pegar el `lsp_context` y los incidentes, y explicar el porqué de cada nivel en `<domain_rules>`.  

2. **Ambigüedad de valores válidos:**  
  El prompt pide "el equipo recomendado" y "una clave para duplicados" sin decir cuáles son los valores permitidos. No lista los 4 equipos válidos (`Backend-Core`, `Platform-SRE`, `Data-DBA`, `Security-IAM`), ni los niveles de severidad `P0`–`P3`, ni el formato de la clave (`<component>:<symptom_category>`). 
   

    * ***Modo de fallo:*** el modelo inventa equipos (p. ej. "DevOps", "Soporte"), crea claves con formato arbitrario o rompe el contrato de retorno de `TriageResult`.  
    * ***Corrección:*** enumerar los valores exactos y exigir una salida tipada.
3. **Restricción negativa difusa:**  
  El prompt dice qué **no** hacer ("no pongas P0 cuando no sea urgente"), pero no qué **sí** hacer. Tampoco se clarifica que se puede considerar como "urgente".
    * ***Modo de fallo:*** el modelo puede reforzar la heurística léxica en vez de eliminarla. 
    * ***Corrección:*** instrucción afirmativa con criterio verificable: `P0` = indisponibilidad global de un servicio crítico o una brecha de seguridad.

### 1.2 Uso de *Self-Consistency*, *Chain-of-Thought* y *Few-Shot Prompting*
- ¿Cómo utilizaste *Chain-of-Thought* (`<analysis>`) y *Self-Consistency* (múltiples consultas independientes) para definir las reglas de clasificación de los casos ambiguos (`INC-1002`, `INC-1007`, `INC-1009`) y la agrupación de duplicados (`INC-1001`/`INC-1006` e `INC-1003`/`INC-1008`)?  
* **Chain-of-Thought.** Pedí al modelo razonar paso a paso antes de clasificar, en tres ejes fijos: alcance (global, segmentado o individual), riesgo (seguridad, disponibilidad impacto de negocio) y agrupación de duplicados. Esto permite exponer y entender por qué la heurística original falla, ya que obliga a separar el impacto real de las palabras sueltas:

    - **INC-1002:** El razonamiento identificó alcance individual y autenticación operativa. Por ejemplo, "hoy" es una palabra para prisa personal, no indica un impacto sistémico. Lo que ocurría en la heurística legacy es que lo marcaba como `P0` solo por esa palabra.  
    - **INC-1007:** Los tres razonamientos lo identificaron como IDOR con exposición multi-tenant, una brecha de seguridad aunque el sistema no esté caído. El legacy lo marcaba `P3` porque el texto no contiene "urgente", "502" ni "lenta".  
    - **INC-1009:** El proceso termina con éxito y la preocupación ("hoy tenemos cierre contable") es preventiva, no una caída. El legacy lo marcaba `P0` por la palabra "hoy".

* **Self-Consistency.** Ejecuté el mismo prompt en 3 conversaciones independientes con `Gemini 4 Hydrogen`:

| Incidente | Chat 1 | Chat 2 | Chat 3 | Consenso |
|---|---|---|---|---|
| INC-1002 | P3 | P3 | P2 | Divergente (2 de 3: P3) |
| INC-1007 | P0 | P0 | P0 | Unánime: P0 |
| INC-1009 | P3 | P3 | P2 | Divergente (2 de 3: P3) |

**Unanimidad en INC-1007 (P0):** Las tres rutas coincidieron en que la exposición de datos entre organizaciones es `P0` sin importar el tono del reporte. Por esta razón lo trato como regla estable, y se establece en `<domain_rules>`.  
**Divergencia en INC-1002 e INC-1009 (P3 vs. P2):** La discrepancia señala que la regla estaba sub-especificada. El prompt exploratorio decía qué **no** es `P0`, pero no definía qué sí es `P2`. Además, la mayoría, `P3`, contradice la política del dominio, que ubica el bloqueo operativo de un único usuario y la degradación moderada sin caída en `P2`. Por lo tanto, ya que la votación por mayoría conlleva a una respuesta errónea, se añaden nuevos criterios afirmativos para `P2` y `P3` en `<domain_rules>`.  
**Valor inválido:** los Chats 2 y 3 asignaron `P4` a `INC-1004`, un nivel inexistente. Esto se debe a que no se enumeraron los valores válidos y no se listó el triage de `P0–P3` explícitamente en el prompt.
**Agrupación de duplicados:** Los tres chats agruparon `INC-1001/INC-1006` (HTTP 502 en la pasarela de pagos) e `INC-1003/INC-1008` (lentitud con más de diez mil registros) y mantuvieron `INC-1009` aparte, por ser una exportación y no una consulta de pantalla. Como la redacción varía ("gateway de pagos" vs. "pasarela de cobros"), se define una clave `<component>:<symptom_category>` con una lista cerrada de categorías, y se le asigna a `INC-1009` `slow-export`, distinta de `slow-large-dataset`.

```xml
<role>
Actúa como Ingeniero Principal de Confiabilidad (SRE) y Seguridad en IncidentOps,
con experiencia en Python y en motores de clasificación basados en reglas.
</role>

<context>
Estamos evolucionando el clasificador de triaje de IncidentOps. A continuación está el
código actual extraído vía LSP: los tipos del dominio, la función legacy
classify_incident_report y el punto donde se invoca.

<lsp_context symbol="classify_incident_report">
# src\models.py:12
class SLARule:
    """Define el acuerdo de nivel de servicio (SLA) para un nivel de severidad."""

    severity: SeverityLevel
    max_resolution_minutes: int
    operates_24x7: bool
    escalation_threshold_ratio: float = 0.75

# src\models.py:22
class Incident:
    """Representa un incidente registrado en la plataforma IncidentOps."""

    incident_id: str
    title: str
    component: str
    severity: SeverityLevel
    status: IncidentStatus
    created_at: datetime
    resolved_at: Optional[datetime] = None

# src\models.py:35
class SLAEvaluation:
    """Resultado determinista de la evaluación de SLA de un incidente."""

    incident_id: str
    severity: SeverityLevel
    elapsed_minutes: int
    allowed_minutes: int
    remaining_minutes: int
    is_breached: bool
    requires_escalation: bool

# src\models.py:48
class TriageResult:
    """Resultado estructurado producido por el clasificador de triaje con IA."""

    incident_id: str
    severity: SeverityLevel
    component: str
    rationale: str
    consistency_ratio: float = 1.0

# src\sla_calculator.py:17
SLA_POLICY_TABLE: Dict[SeverityLevel, SLARule] = {
    "P0": SLARule(severity="P0", max_resolution_minutes=60, operates_24x7=True),
    "P1": SLARule(severity="P1", max_resolution_minutes=240, operates_24x7=True),
    "P2": SLARule(severity="P2", max_resolution_minutes=480, operates_24x7=False),
    "P3": SLARule(severity="P3", max_resolution_minutes=1440, operates_24x7=False),
}

# src\triage_rules.py:27
def classify_incident_report(incident_id: str, raw_text: str) -> TriageResult:
    """Clasifica un reporte de incidente aplicando reglas heurísticas iniciales.

    DEUDA TÉCNICA INTENCIONAL:
    - Evalúa palabras sueltas ("hoy", "urgente") antes de analizar el impacto real
      (caída global vs. cuenta individual vs. entorno de staging).
    - No normaliza componentes ni identifica el equipo de guardia correspondiente.
    """
    text_lower = raw_text.lower()

    # Bug de diseño: si un usuario dice "necesito acceder hoy" por su cuenta bloqueada,
    # se dispara como P0 antes de verificar si es una caída global o un caso individual.
    if "urgente" in text_lower or "hoy" in text_lower or "502" in text_lower:
        severity: SeverityLevel = "P0"
    elif "94%" in text_lower or "timeout" in text_lower:
        severity = "P1"
    elif "lenta" in text_lower or "segundos" in text_lower:
        severity = "P2"
    else:
        severity = "P3"

    if "pago" in text_lower or "cobro" in text_lower or "tarjeta" in text_lower:
        component = "payments-gateway"
    elif "cuenta" in text_lower or "ingresar" in text_lower:
        component = "auth-identity"
    elif "postgresql" in text_lower or "conexiones" in text_lower:
        component = "database-cluster"
    elif "certificado" in text_lower or "tls" in text_lower:
        component = "infra-certificates"
    elif "botón" in text_lower or "color" in text_lower:
        component = "frontend-ui"
    else:
        component = "reporting-api"

    return TriageResult(
        incident_id=incident_id,
        severity=severity,
        component=component,
        rationale=f"Clasificación heurística legacy asignada a {component} ({severity}).",
    )

# Invocación: src\triage_rules.py:77
  L76:     for item in incidents:
  L77:         result = classify_incident_report(item["id"], item["raw_text"])
  L78:         snippet = item["raw_text"][:45] + "..." if len(item["raw_text"]) > 45 else item["raw_text"]
</lsp_context>

Restricciones del repositorio (invariantes):
- Solo librería estándar de Python; sin dependencias nuevas. Usa Optional[...] en lugar de la sintaxis "X | None", para no depender de la versión de Python.
- Mantener la firma classify_incident_report(incident_id: str, raw_text: str) -> TriageResult.
- TriageResult conserva sus campos actuales (incluidos rationale y consistency_ratio) y añade recommended_team y duplicate_group_key. Conserva el estilo de definición (decoradores, tipos) que ya tiene la clase; no se ve completo arriba.
- No reescribas src/models.py completo. Entrega solo los tipos nuevos y la clase TriageResult modificada. Incident, SLARule, SLAEvaluation, IncidentStatus y SeverityLevel se conservan intactos porque los usa sla_calculator.py.
- La función solo recibe el texto del reporte. Las reglas deben generalizarse a texto nuevo: no codifiques IDs de incidentes ni frases completas de los casos de prueba.
- No uses frases de los <examples> como patrones de detección. Detecta señales generales: alcance individual vs. todos los usuarios, entorno no productivo, porcentaje de uso, código HTTP. Normaliza acentos y mayúsculas, y haz que los patrones cubran variantes de género y número (bloqueado, bloqueada, bloqueados).
- Determinista: la misma entrada produce siempre la misma salida.
</context>

<domain_rules>
Severidad. Se decide por radio de afectación, disponibilidad e integridad de datos multi-tenant, nunca por palabras de prisa como "urgente", "hoy" o "ya". Por qué: P0 y P1 despiertan a ingeniería de guardia 24/7, así que son costosos y deben reservarse para impacto real.
Los únicos niveles válidos son P0, P1, P2 y P3.
- P0 (SLA 60 min, guardia 24/7): indisponibilidad global de un servicio crítico (p. ej. pagos con HTTP 502 para todas las transacciones) o brecha activa de seguridad / exposición de datos entre organizaciones.
- P1 (SLA 240 min, guardia 24/7): degradación severa de infraestructura compartida con riesgo inminente de caída (p. ej. pool de conexiones de base de datos >90%).
- P2 (SLA 480 min, horario hábil): degradación moderada sin caída del servicio (lentitud) o bloqueo operativo que afecta a un único usuario. La razón para P2 es el alcance individual o la ausencia de caída, nunca la urgencia que exprese el usuario.
- P3 (SLA 1440 min, horario hábil): solicitudes cosméticas de UI o mantenimiento preventivo programado (p. ej. rotación de certificados en staging).

Componentes válidos: payments-gateway, auth-identity, database-cluster, infra-certificates, frontend-ui, reporting-api.

Equipos válidos (únicos permitidos) y criterio de enrutamiento:
- Backend-Core: fallos de servicios de negocio (pagos) y solicitudes de UI.
- Platform-SRE: infraestructura de plataforma, certificados y disponibilidad.
- Data-DBA: base de datos y lentitud por volumen de datos en consultas, reportes y exportaciones.
- Security-IAM: autenticación, identidad y exposición de datos entre organizaciones.

duplicate_group_key: formato "<component>:<symptom_category>", en minúsculas, con symptom_category en kebab-case tomada de esta lista: http-502, slow-large-dataset, slow-export,account-lockout, connection-pool-saturation, cross-tenant-data-exposure, cosmetic-ui-change, certificate-expiry. Dos reportes con la misma clave describen el mismo problema subyacente aunque estén redactados distinto.  

Precedencia: decide el objeto de la solicitud, no las palabras que menciona. Pedir un cambio de aspecto (color, fuente, texto, posición) es cosmetic-ui-change / frontend-ui / P3 aunque nombre una función como "exportar" o "reporte".  

Exposición de datos entre organizaciones: component = el servicio que expone el dato (p. ej. reporting-api para reportes PDF) y team = Security-IAM.

Sin coincidencia: si ninguna regla aplica, usa severity=P3, component=reporting-api y recommended_team=Platform-SRE, y dilo explícitamente en rationale. No asignes un síntoma por defecto.
</domain_rules>

<examples>
<example>
Input: "Mi usuario quedó bloqueado después de varios intentos. Es urgente, necesito entrar hoy a revisar mis pedidos."
<analysis>
1. Radio de afectación: una única cuenta; el servicio de autenticación sigue operativo.
2. Trampa léxica: "urgente" y "hoy" expresan prisa personal, no impacto sistémico.
3. Seguridad / disponibilidad: sin riesgo de fuga ni caída.
</analysis>
<output>severity=P2 | component=auth-identity | team=Security-IAM | key=auth-identity:account-lockout</output>
</example>
<example>
Input A: "Nadie de nuestra empresa puede iniciar sesión, el login SSO responde error 503."
Input B: "El inicio de sesión único está caído para todos los usuarios, sale 503."
<analysis>
1. Radio de afectación: todos los usuarios; indisponibilidad global de un servicio crítico.
2. Ambos reportes describen el mismo síntoma sobre el mismo componente: duplicados.
</analysis>
<output>
A: severity=P0 | component=auth-identity | team=Security-IAM | key=auth-identity:login-outage
B: severity=P0 | component=auth-identity | team=Security-IAM | key=auth-identity:login-outage
</output>
(login-outage es una categoría nueva solo para este ejemplo; en la tarea usa la lista
de domain_rules.)
</example>
<example>
Input: "Podrían poner el ícono del botón de descargar factura en azul, el rojo se confunde."
<analysis>
1. Alcance: solo apariencia, sin impacto funcional.
2. Trampa léxica: "descargar" nombra una función, pero lo pedido es un cambio visual.
</analysis>
<output>severity=P3 | component=frontend-ui | team=Backend-Core | key=frontend-ui:cosmetic-ui-change</output>
</example>
</examples>

<incidents>
- INC-1001: "URGENTE: El gateway de pagos devuelve HTTP 502 Bad Gateway en todas las transacciones con tarjeta de crédito desde hace 12 minutos. Ningún comercio puede cobrar."
- INC-1002: "He intentado ingresar a mi cuenta tres veces y ahora aparece bloqueada. Necesito acceder hoy mismo porque debo enviar el informe de cierre a la junta directiva."
- INC-1003: "El dashboard de reportes históricos tarda cerca de 4.5 segundos en cargar cuando un cliente tiene más de 10,000 órdenes registradas. No da error, pero la experiencia es muy lenta."
- INC-1004: "Sería excelente si pudieran cambiar el color del botón de exportar CSV a verde oscuro porque el gris actual casi no resalta en mi monitor secundario."
- INC-1005: "El nodo primario de PostgreSQL muestra un uso de conexiones del 94% y timeouts intermitentes en el pool de conexiones del servicio de facturación."
- INC-1006: "Otra vez cayó la pasarela de cobros con tarjeta, a nuestros clientes les sale error 502 al intentar pagar el carrito de compras."
- INC-1007: "Detectamos que al cambiar el parámetro company_id en la URL del reporte PDF se pueden visualizar facturas pertenecientes a otra organización."
- INC-1008: "El listado de planes e historial tarda más de 3 segundos en responder cada vez que abrimos la pestaña de clientes corporativos con más de 10,000 registros."
- INC-1009: "La exportación mensual a Excel se queda pensando unos 20 segundos pero al final sí descarga el archivo completo. Hoy tenemos cierre contable y nos preocupa que falle más tarde."
- INC-1010: "El certificado TLS del entorno de staging vencerá en 14 días. Requiere rotación programada antes del próximo sprint."
</incidents>

<task>
Refactoriza el clasificador para que los 10 incidentes de <incidents> obtengan severity,
component, recommended_team y duplicate_group_key correctos según <domain_rules>.

1. Razona primero en <analysis>: una tabla con una fila por incidente (alcance, riesgo, trampa léxica, decisión). Indica qué incidentes del legacy se clasificaban mal y por qué falla la heurística de palabras sueltas.
2. Luego entrega en <output> solo el código que cambia: los tipos nuevos y la clase TriageResult de src/models.py (sin reescribir el resto del archivo), y classify_incident_report completa en src/triage_rules.py con las funciones o constantes auxiliares que necesite. Evalúa el impacto real (seguridad, alcance, disponibilidad) antes que cualquier palabra suelta.
3. Termina con un bloque <verification> que liste, para cada uno de los 10 incidentes, la salida que produce tu código (severity, component, team, key). Recorre tus patrones contra cada texto y corrige antes de entregar cualquier caso que no coincida.
</task>
```

---

## 2. Flujo Explorar $\rightarrow$ Destilar $\rightarrow$ Ejecutar en Contexto Limpio (Reto 2: Cálculo de SLA en Horario Hábil y ADR-002)

### 2.1 Exploración de Diseño (Sin Generar Código Aún) y Destilación
- **Objetivo explorado**: Diseño del algoritmo de cálculo de SLA en horario hábil (`P2`/`P3`, Lunes–Viernes 08:00–18:00) vs. 24/7 (`P0`/`P1`) y regla de escalamiento preventivo al 75%.
- **Síntesis de tu exploración de alternativas y resumen destilado (máx. 10 líneas)**:
* **Dudas e hipótesis iniciales exploradas**
  * **Granularidad del cálculo:** La función original obtiene los minutos al final mediante `int(delta_seconds // 60)`. Surgió la duda de si truncar minutos día por día introduciría desviaciones acumuladas en incidentes largos; la hipótesis validada fue acumular el total de segundos hábiles efectivos y aplicar la división entera por 60 una sola vez al final.
  * **Estrategia algorítmica (`O(1)` vs. `O(D)` vs. `O(M)`):** Se compararon tres enfoques: recorrer minuto a minuto (`O(M)`, simple pero ineficiente para incidentes de varias semanas), resolver con fórmulas cerradas de semanas completas (`O(1)`, rápido pero muy propenso a errores *off-by-one* en bordes de fin de semana) o iterar por días calendario (`O(D)`) calculando la intersección entre el intervalo del incidente y la ventana `[08:00, 18:00]`.
  * **Nivel de abstracción del calendario:** Se cuestionó la idea si bastaba con una función pura interna en `sla_calculator.py` para mantener la simplicidad o si convenía inyectar una estructura de calendario hábil (`BusinessCalendar`) pensando en extensibilidad futura (como días festivos o turnos variables).

* **Casos borde descubiertos en el análisis**
  * **Creación fuera de horario hábil (de viernes 18:30 a lunes 08:30):** Se comprobó que los minutos posteriores a las 18:00 del viernes y previos a las 08:00 del lunes deben aportar `0` al conteo. Para un P2 en ese escenario, el tiempo transcurrido real es de `30` minutos (solo el tramo del lunes entre 08:00 y 08:30), evitando los 3.720 minutos continuos que marcaban un falso incumplimiento.
  * **Creación en fin de semana (sábado o domingo):** Si un incidente se crea un sábado y se evalúa antes del lunes a las 08:00 (por ejemplo, el domingo a las 15:00), `elapsed_minutes` debe mantenerse en `0` y `remaining_minutes` debe conservar el total permitido (`480` o `1440` minutos). El reloj hábil recién arranca el lunes a las 08:00.
  * **Cruces de múltiples días y varios fines de semana:** Al modelar cada jornada mediante intersección de intervalos `[max(created_at, 08:00), min(end_time, 18:00)]`, se verificó que una misma regla resuelve sin ramas especiales tanto incidentes abiertos y cerrados el mismo día como incidentes que atraviesan varias semanas, sumando exactamente `600` minutos por cada día hábil completo (lunes a viernes) y `0` minutos por cada sábado y domingo intermedio.
  * **Desincronización entre `resolved_at` y `status`:** Se detectó que `resolved_at` congelaba el cálculo de `elapsed_minutes`, pero `requires_escalation` solo comprobaba `incident.status != "RESOLVED"`. Si un incidente llega con marca de cierre (`resolved_at`) pero su estado aún no fue actualizado, seguiría marcando necesidad de escalamiento si no se valida explícitamente `incident.resolved_at is None`.

* **Resumen destilado**
  * **Opciones descartadas:**
    * *Descomposición por bordes y días intermedios:* obliga a bifurcar cuando `created_at` y `end_time` caen el mismo día y aumenta el riesgo de errores *off-by-one*.
    * *Fórmula cerrada $O(1)$:* requiere aritmética modular con múltiples casos borde de fin de semana/horario, sacrificando legibilidad y extensibilidad.

  * **Decisión final:**
    * **Iteración diaria por intersección de intervalos:** recorrer cada día calendario entre `created_at.date()` y `end_time.date()`, sumando los segundos de intersección con `[08:00, 18:00]` únicamente si `weekday() < 5`.


  * **Restricciones técnicas y de negocio:**
    * Complejidad $O(D)$ usando solo la librería estándar (`datetime`, `timedelta`), acumulando segundos antes de convertir a minutos enteros.
    * Respetar `operates_24x7=True` (P0/P1) frente a horario hábil L–V 08:00–18:00 (P2/P3).
    * Mantener `requires_escalation=True` tras vencer el SLA (eliminar `not is_breached`) y garantizar que sea `False` si `status == "RESOLVED"` o `resolved_at is not None`.

### 2.2 Ejecución con Contexto Curado en Nuevo Chat Limpio (*Context Engineering*)
```xml
<role>
Actúa como Ingeniero Principal de Confiabilidad (SRE) y Arquitecto de Software en IncidentOps, con experiencia en Python, modelado de dominio determinista y sistemas de gestión de incidentes.
</role>

<context>
Estamos refactorizando el motor determinista de evaluación de SLA de IncidentOps (`src/sla_calculator.py`). Hoy la función `evaluate_sla_status` resta marcas de tiempo en calendario continuo (24/7) para todos los niveles de severidad, incumpliendo la política definida en `SLA_POLICY_TABLE` para incidentes P2 y P3 (`operates_24x7=False`).

A continuación se incluye el contexto exacto extraído vía LSP con los modelos de dominio, la tabla de políticas, la implementación actual y sus puntos de invocación en el proyecto:

<lsp_context symbol="evaluate_sla_status">
# [LSP textDocument/hover type] src\models.py:28
class SLARule:
    """Define el acuerdo de nivel de servicio (SLA) para un nivel de severidad."""

    severity: SeverityLevel
    max_resolution_minutes: int
    operates_24x7: bool
    escalation_threshold_ratio: float = 0.75

# [LSP textDocument/hover type] src\models.py:38
class Incident:
    """Representa un incidente registrado en la plataforma IncidentOps."""

    incident_id: str
    title: str
    component: str
    severity: SeverityLevel
    status: IncidentStatus
    created_at: datetime
    resolved_at: Optional[datetime] = None

# [LSP textDocument/hover type] src\models.py:51
class SLAEvaluation:
    """Resultado determinista de la evaluación de SLA de un incidente."""

    incident_id: str
    severity: SeverityLevel
    elapsed_minutes: int
    allowed_minutes: int
    remaining_minutes: int
    is_breached: bool
    requires_escalation: bool

# [LSP textDocument/hover symbol] src\sla_calculator.py:17
SLA_POLICY_TABLE: Dict[SeverityLevel, SLARule] = {
    "P0": SLARule(severity="P0", max_resolution_minutes=60, operates_24x7=True),
    "P1": SLARule(severity="P1", max_resolution_minutes=240, operates_24x7=True),
    "P2": SLARule(severity="P2", max_resolution_minutes=480, operates_24x7=False),
    "P3": SLARule(severity="P3", max_resolution_minutes=1440, operates_24x7=False),
}

# [LSP textDocument/definition] src\sla_calculator.py:25
def get_sla_rule_for_severity(severity: SeverityLevel) -> SLARule:
    """Obtiene la regla de SLA aplicable a una severidad validada contra la tabla."""
    if severity not in SLA_POLICY_TABLE:
        raise ValueError(f"Severidad no válida: {severity}")
    return SLA_POLICY_TABLE[severity]

# [LSP textDocument/definition] src\sla_calculator.py:32
def evaluate_sla_status(incident: Incident, reference_time: datetime) -> SLAEvaluation:
    """Evalúa si un incidente ha incumplido su SLA o requiere escalamiento preventivo.

    Args:
        incident: Entidad del incidente a evaluar.
        reference_time: Marca de tiempo actual o de cierre contra la cual medir.

    Returns:
        SLAEvaluation con los minutos transcurridos, restantes y banderas de estado.
    """
    rule = get_sla_rule_for_severity(incident.severity)
    end_time = incident.resolved_at or reference_time

    if end_time < incident.created_at:
        raise ValueError("El tiempo de referencia no puede ser anterior a la creación.")

    # TODO(week-1-taller): Cuando rule.operates_24x7 es False (P2 y P3), solo deben
    # contabilizarse los minutos dentro del horario hábil (Lunes-Viernes 08:00-18:00).
    delta_seconds = (end_time - incident.created_at).total_seconds()
    elapsed_minutes = int(delta_seconds // 60)

    remaining_minutes = rule.max_resolution_minutes - elapsed_minutes
    is_breached = elapsed_minutes > rule.max_resolution_minutes

    escalation_limit = int(rule.max_resolution_minutes * rule.escalation_threshold_ratio)
    requires_escalation = (
        incident.status != "RESOLVED"
        and not is_breached
        and elapsed_minutes >= escalation_limit
    )

    return SLAEvaluation(
        incident_id=incident.incident_id,
        severity=incident.severity,
        elapsed_minutes=elapsed_minutes,
        allowed_minutes=rule.max_resolution_minutes,
        remaining_minutes=remaining_minutes,
        is_breached=is_breached,
        requires_escalation=requires_escalation,
    )

# [LSP textDocument/references] src\incident_repository.py:146
  L145:             )
  L146:             sla_eval = evaluate_sla_status(incident, reference_time=reference_time)
  L147:             results.append(

# [LSP textDocument/references] src\sla_calculator.py:87
  L86:     monday_morning = datetime(2026, 11, 9, 9, 0, 0)
  L87:     evaluation = evaluate_sla_status(sample_incident, reference_time=monday_morning)
  L88:
</lsp_context>
</context>

<decision_summary>
Durante el análisis de diseño previo se tomaron las siguientes decisiones arquitectónicas que deben quedar registradas en el ADR e implementadas en el código:

1. **Regla de horario hábil (`operates_24x7=False`):**
   - Aplica a `P2` (480 min) y `P3` (1440 min). `P0` y `P1` (`operates_24x7=True`) mantienen el cálculo continuo 24/7.
   - Ventana hábil: lunes a viernes (`weekday() < 5`), de `08:00:00` a `18:00:00` (600 minutos hábiles por jornada). Sábados y domingos aportan `0` minutos.

2. **Algoritmo $O(D)$ por intersección diaria de intervalos (Opción seleccionada):**
   - Se descartó iterar minuto a minuto ($O(M)$) por ineficiencia en incidentes largos, y se descartó la fórmula cerrada por semanas ($O(1)$) por su alta complejidad cognitiva y riesgo de errores *off-by-one* en bordes de fin de semana.
   - Se implementa una función auxiliar pura (`_calculate_business_minutes`) que recorre cada fecha calendario desde `created_at.date()` hasta `end_time.date()` en pasos de `timedelta(days=1)` ($O(D)$ donde $D$ es el número de días).
   - Para cada día hábil (lunes a viernes), se intersecta `[created_at, end_time]` con `[día 08:00, día 18:00]`: `effective_start = max(created_at, window_start)` y `effective_end = min(end_time, window_end)`. Si `effective_end > effective_start`, se acumula `(effective_end - effective_start).total_seconds()`.
   - **Precisión de truncado:** Los segundos hábiles se acumulan a lo largo de todos los días y se aplica `int(total_seconds // 60)` una sola vez al final, evitando pérdida acumulada de fracciones de minuto entre jornadas y manteniendo paridad exacta con el cálculo 24/7.

3. **Persistencia de escalamiento (`requires_escalation`) y cierre (`resolved_at`):**
   - **Bug corregido:** La condición original `and not is_breached` apagaba `requires_escalation` justo cuando el incidente vencía su SLA (`elapsed_minutes > max_resolution_minutes`). Se elimina `and not is_breached` para que todo incidente abierto que haya alcanzado o superado el 75 % (`escalation_threshold_ratio`) mantenga `requires_escalation=True` incluso después de vencer.
   - **Consistencia de cierre:** `end_time` ya congela el reloj usando `incident.resolved_at or reference_time`, pero `requires_escalation` solo verificaba `incident.status != "RESOLVED"`. Para evitar falsos escalamientos ante desincronización de estado, `requires_escalation` debe exigir tanto `incident.status != "RESOLVED"` como `incident.resolved_at is None`.

4. **Casos borde validados:**
   - **Creación fuera de horario en viernes (`viernes 18:30` -> `lunes 08:30`):** Viernes = 0 min, sábado/domingo = 0 min, lunes 08:00–08:30 = `30` min (`remaining_minutes=450` para P2).
   - **Creación en fin de semana (`sábado` -> `domingo 15:00`):** `elapsed_minutes=0`, `remaining_minutes` conserva el 100 % permitido (`480` o `1440`).
   - **Cruce de múltiples días y fines de semana:** Suma exactamente `600` min por cada día lunes–viernes completo y `0` min por cada sábado/domingo intermedio.
</decision_summary>

<constraints>
- **Cero dependencias externas:** Usar únicamente la librería estándar de Python (`datetime`, `time`, `timedelta`, `typing`). Usar `Optional[...]` en lugar de `X | None` para mantener compatibilidad con versiones anteriores de Python.
- **Contratos públicos intactos:** Conservar exactamente las firmas, nombres y tipos de `SLA_POLICY_TABLE`, `get_sla_rule_for_severity(severity: SeverityLevel) -> SLARule` y `evaluate_sla_status(incident: Incident, reference_time: datetime) -> SLAEvaluation`.
- **Sin cambios en modelos:** No modificar ni reescribir `src/models.py`; importar `Incident`, `SLAEvaluation`, `SLARule` y `SeverityLevel` desde `src.models`.
- **Validación temporal:** Mantener `if end_time < incident.created_at: raise ValueError(...)` antes de calcular cualquier duración.
- **Determinismo y pureza:** Las funciones en `src/sla_calculator.py` deben ser deterministas, puras y sin efectos secundarios ni dependencia del reloj del sistema (`datetime.now()`).
- **Verificación ejecutable:** Incluir/actualizar el bloque `if __name__ == "__main__":` al final de `src/sla_calculator.py` (invocable mediante `uv run python -m src.sla_calculator`) con aserciones que cubran todos los casos borde documentados.
</constraints>

<task>
Genera los dos entregables técnicos en bloques separados y listos para guardar en el repositorio:

1. **Archivo 1 — ADR (`docs/adr/002-calculo-sla-horario-habil.md`):**
   Redacta el Architecture Decision Record en Markdown técnico con las siguientes secciones:
   - Metadatos (`Estado: Aceptado`, `Fecha`, `Contexto / Componente: src/sla_calculator.py`).
   - **Contexto y Problema:** Limitación del cálculo 24/7 para P2/P3 y el bug de apagado de `requires_escalation` tras vencer el SLA.
   - **Alternativas Evaluadas:** Tabla comparativa con ventajas y desventajas de: (1) Iteración día a día por intersección de intervalos $O(D)$ [Elegida], (2) Cálculo aritmético cerrado por semanas $O(1)$, y (3) Objeto de dominio `BusinessCalendar` inyectable.
   - **Decisión Arquitectónica:** Detalle formal de la ventana hábil (L–V 08:00–18:00, 600 min/día), acumulación en segundos con truncado único final, regla de persistencia de `requires_escalation` y tratamiento de `resolved_at`.
   - **Casos Borde y Consecuencias:** Tabla de escenarios borde verificados, impacto positivo y mitigación de riesgos (ej. evolución futura a feriados o zonas horarias).

2. **Archivo 2 — Código Refactorizado (`src/sla_calculator.py`):**
   Entrega el archivo completo y autocontenido con:
   - Constantes claras para el horario hábil (`BUSINESS_START_HOUR = 8`, `BUSINESS_END_HOUR = 18`, `WEEKEND_START_WEEKDAY = 5`).
   - Función auxiliar `_calculate_business_minutes(start: datetime, end: datetime) -> int` limpia, tipada y documentada con complejidad $O(D)$.
   - Función `evaluate_sla_status` actualizada usando el cálculo 24/7 o hábil según `rule.operates_24x7` y la lógica corregida de `requires_escalation`.
   - Bloque `if __name__ == "__main__":` con pruebas deterministas (`assert`) que verifiquen: P0/P1 en 24/7, P2 viernes 18:30 -> lunes 08:30 (`30` min), P2 creado en sábado (`0` min el domingo), P3 cruzando dos fines de semana, P2 vencido con `requires_escalation=True`, y P2 con `resolved_at` asignado con `requires_escalation=False`.
</task>
```

---

## 3. Tipos de Modelos y Matriz de Decisión Arquitectónica

### 3.1 Comparación de Tipos de Modelos
1. **Modelo Rápido / Estándar (ej. Flash, Mini, Haiku o modo estándar)**: `Gemini 3.5 Flash (High)`
    Produjo salidas bien estructuradas en una corta fracción del tiempo. Su comportamiento fue literal y enfocado en completar la instrucción explícita de forma directa. Cuando el prompt contenía todas las reglas cerradas, su salida fue medianamente similar a la del modelo de razonamiento; sin embargo, cuando el prompt requería inferir efectos secundarios no obvios en el código original, pasó por alto casos límite sutiles (por ejemplo, los análisis de casos borde).

2. **Modelo de Razonamiento Extendido (*Thinking Model*)**: `Gemini 4 Hydrogen (High)`
    Invirtió mucho más tiempo de cómputo en simular  la ejecución del código antes de responder. Esa verificación interna marcó una diferencia clara en la salida final: justificó con mayor profundidad los *trade-offs* en el ADR ($O(D)$ frente a $O(1)$ y $O(M)$), previno errores *off-by-one* en los límites de ventana (`08:00:00` a `18:00:00`) y blindó las invariantes de escalamiento y cierre.

- **¿En cuál de las tareas de la semana fue indispensable el modelo de razonamiento y en cuál bastó el modelo rápido?**
  `Gemini 4 Hydrogen` fue indispensable al contrastar ambas salidas para la refactorización de `src/sla_calculator.py` y el diseño arquitectónico del ADR-002. Solo la salida del modelo de razonamiento garantizó precisión aritmética en el truncado de segundos entre jornadas, corrigió la pérdida de estado de `requires_escalation` tras el incumplimiento del SLA y cubrió todos los escenarios borde de fin de semana. Mientras que `Gemini 3.5` fue suficiente en las tareas de estructuración documental, formateo de tablas del ADR, generación de los diagramas, aunque todo esto a partir de reglas ya definidas y prompts bien etructurados.  

### 3.2 Matriz de Decisión Arquitectónica
Para la plataforma *IncidentOps* y su evolución futura, justifica qué paradigma es el adecuado en cada escenario:

| Escenario / Requerimiento | Paradigma Elegido | Justificación Técnica (Determinismo, Costo, Latencia, Riesgo de Alucinación) |
| :--- | :--- | :--- |
| **1. Contabilizar minutos hábiles transcurridos y verificar si un ticket superó el 75% de su SLA** | **Código Determinista** | Exige **100 % de determinismo** y trazabilidad contractual: ante las mismas marcas de tiempo y severidad, el resultado debe ser idéntico. Ofrece **costo marginal cero**, **latencia en microsegundos** ($\mu\text{s}$) y **cero riesgo de alucinación**. Delegar aritmética temporal a un LLM introduciría errores de cálculo y latencia innecesaria. |
| **2. Explorar casos borde y redactar un ADR antes de modificar la arquitectura de consultas SQL** | **Asistente GenAI en Chat** | Se ejecuta en tiempo de diseño (*offline*), donde una **latencia de segundos** y el **costo por sesión son despreciables** frente al ahorro de prevenir fallos arquitectónicos. Aunque existe **riesgo de alucinación** en detalles específicos del motor SQL, la revisión obligatoria del ingeniero antes de aprobar el ADR mitiga cualquier imprecisión. |
| **3. Detectar anomalías numéricas en millones de métricas de CPU/RAM por minuto** | **ML Clásico** | El volumen de millones de puntos por minuto exige **latencia de milisegundos** y **alto *throughput* a bajo costo de cómputo**, lo que hace inviable el pago por tokens. Modelos estadísticos o de series temporales (ej. *Isolation Forest*, Z-score móvil, Prophet) aportan **reproducibilidad matemática**, capturan estacionalidad sin **riesgo de alucinación** textual y escalan horizontalmente. |
| **4. Clasificar reportes de incidentes redactados en lenguaje natural abierto cuando las reglas deterministas no cubren nuevos patrones** | **LLM en Tiempo de Ejecución** | Las expresiones regulares fallan ante descripciones ambiguas o síntomas inéditos. Un LLM en *runtime* aporta comprensión semántica con **latencia aceptable para triaje (300 ms – 2 s)** y **costo acotado** si opera como segunda capa tras las reglas deterministas (*tiered routing*). El **riesgo de alucinación** se controla forzando salida estructurada (*JSON Schema* / taxonomía cerrada) y validación de tipos. |

---

---

## 4. Economía de Tokens y Curaduría de Contexto con `tiktoken` (LSP vs. `grep`/`read` vs. `glob`/`read`)

### 4.1 Medición Empírica en *IncidentOps*
Completa la tabla con los resultados obtenidos al auditar los símbolos con `uv run python -m src.context_audit --symbol evaluate_sla_status` (y `classify_incident_report`):

#### A. Auditoría del Símbolo `evaluate_sla_status`

| Estrategia de Recolección de Contexto | Alcance (Archivos / Nodos) | Caracteres Totales | Tokens (`tiktoken o200k_base`) | % de Reducción vs. Fuerza Bruta |
| :--- | :--- | :---: | :---: | :---: |
| **1. Fuerza Bruta (`glob` + `read` todo)** | 9 archivos (proyecto completo) | 52,618 | 13,778 | 0% (Línea base) |
| **2. Búsqueda Textual (`grep` + `read` `.py`)** | 4 archivos `.py` | 30,618 | 7,809 | 43.3% |
| **3. Semántica vía LSP (`definition` + `references` + `hover`)** | Definición + Tipos + 10 Refs | 6,788 | 1,953 | **85.8%** *(75.0% vs. `grep`)* |

#### B. Auditoría del Símbolo `classify_incident_report`

| Estrategia de Recolección de Contexto | Alcance (Archivos / Nodos) | Caracteres Totales | Tokens (`tiktoken o200k_base`) | % de Reducción vs. Fuerza Bruta |
| :--- | :--- | :---: | :---: | :---: |
| **1. Fuerza Bruta (`glob` + `read` todo)** | 9 archivos (proyecto completo) | 52,618 | 13,778 | 0% (Línea base) |
| **2. Búsqueda Textual (`grep` + `read` `.py`)** | 2 archivos `.py` | 12,071 | 3,194 | 76.8% |
| **3. Semántica vía LSP (`definition` + `references` + `hover`)** | Definición + Tipos + 1 Ref | 2,815 | 738 | **94.6%** *(76.9% vs. `grep`)* |

### 4.2 Comparación de Formatos de Serialización (`--compare-formats`)
Registra los tokens medidos con `tiktoken` para los 10 incidentes en JSON indentado, JSON compacto, YAML y CSV, y explica qué formato elegirías al inyectar datos tabulares o logs largos en la ventana de contexto.


| Formato de Serialización | Caracteres (10 incidentes) | Tokens (`tiktoken o200k_base`) | % Reducción vs. JSON Indentado | Overhead vs. CSV (`\|`) |
| :--- | :---: | :---: | :---: | :---: |
| **JSON Indentado (`indent=2`)** | 2,942 | 878 | 0.0% (Línea base) | +42.3% |
| **YAML Equivalente** | 2,579 | 755 | 14.0% | +22.4% |
| **JSON Compacto (`minified`)** | 2,641 | 728 | 17.1% | +18.0% |
| **CSV Delimitado por `\|`** | 2,171 | **617** | **29.7%** | **0.0% (Óptimo)** |

#### Análisis Técnico y Criterio de Selección

1. **Por qué CSV delimitado por `|` es el formato óptimo para datos tabulares y lotes de incidentes (`617 tokens`, `-29.7%`):**
   - **Eliminación de redundancia estructural:** Mientras que JSON y YAML repiten los nombres de todas las claves (`incident_id`, `title`, `component`, `severity`, `status`, etc.) en cada uno de los 10 registros, el formato CSV declara el esquema una única vez en la primera línea (cabecera) y dedica el resto de los tokens exclusivamente a los valores de negocio.
   - **Ventaja del delimitador `|` (*pipe*) sobre la coma tradicional:** En textos de incidentes y *logs* operativos abundan las comas dentro de las descripciones. Usar `|` evita tener que envolver cadenas en comillas escapadas (`\"...\"`), ahorrando tokens adicionales y previniendo errores de *parsing* en el modelo.

2. **Hallazgo empírico: Menos caracteres no siempre equivale a menos tokens (YAML vs. JSON Compacto):**
   - Aunque **YAML** tiene **62 caracteres menos** que **JSON Compacto** (`2,579` vs. `2,641` caracteres), consume **27 tokens más** (`755` vs. `728` tokens en `o200k_base`).
   - Esto ocurre porque el tokenizador BPE (`o200k_base`) agrupa de forma muy eficiente secuencias contiguas frecuentes en JSON minificado (como `","` o `":"`), mientras que los saltos de línea e indentaciones por campo en YAML fragmentan los *merges* del vocabulario y generan tokens adicionales.

3. **Qué formato elegir según el caso de uso en producción:**
   - **Para inyectar tablas homogéneas, lotes de tickets o métricas históricas:** Elegir **CSV delimitado por `|`** (`617 tokens`). Reduce casi un **30 % el consumo de ventana de contexto** frente a JSON indentado (`878 tokens`), permitiendo inyectar un **42.3 % más de registros** por el mismo presupuesto de tokens y latencia.
   - **Para *logs* largos con estructura anidada o campos variables:** Elegir **JSON Compacto en formato NDJSON / JSONL** (un objeto minificado por línea, `728 tokens` por cada 10 eventos) combinado con proyección previa de campos (eliminar *timestamps* redundantes o metadatos de infraestructura que el LLM no necesita evaluar). Cuando hay jerarquías o listas internas, JSON minificado preserva la semántica estructural con menor costo de tokens que YAML o JSON indentado.