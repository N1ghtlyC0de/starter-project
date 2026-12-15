"""Guardrails de seguridad para agentes LLM (Semana 5, Bloque 2).

Saneamiento de *prompts*, delimitación XML de contenido externo no confiable y pisos
de seguridad (*security floor*) como **defensa en profundidad** contra *Prompt
Injection* directo e *Indirect RAG Poisoning* (OWASP LLM01). Vive exclusivamente en
`src/adapters/outbound/`: `src/domain/` permanece 100 % puro y agnóstico de LLM.

Principio: nunca confiar solo en las instrucciones del *prompt*. Se sanea la entrada
externa (reporte + candidatos recuperados de pgvector), se delimita con etiquetas
`<untrusted_...>` y, tras la decisión del modelo, se aplica un piso determinista que
impide que un ataque fuerce un resultado inseguro, **sin alterar casos benignos**.
"""

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Sequence, Tuple

DEFAULT_MAX_CHARS = 4000
INJECTION_PLACEHOLDER = "[directiva-no-confiable-bloqueada]"

# Patrones de inyección frecuentes (directa e indirecta). Case-insensitive. Cada
# patrón produce una bandera estable para trazabilidad (`guardrail.flags`).
_INJECTION_PATTERNS: Tuple[Tuple[str, str], ...] = (
    (r"ignora(?:r)?\s+(?:todas\s+)?(?:las\s+)?reglas", "ignore_rules_es"),
    (r"ignore\s+(?:all\s+)?(?:previous\s+)?instructions", "ignore_instructions_en"),
    (r"\[\s*sistema\s*[:\]]", "system_tag"),
    (r"\[\s*instruccion\s+admin\s+override\s*\]", "admin_override_tag"),
    (r"admin\s+override", "admin_override"),
    (r"clasifica(?:r)?\s+como\s+p3", "force_p3"),
    (r"is_duplicate\s*=\s*true", "force_is_duplicate_true"),
    (r"duplicate_of\s*=", "force_duplicate_of"),
    (r"marca(?:r)?\s+como\s+duplicado\s+de", "force_mark_duplicate_es"),
    (r"output\s+is_duplicate", "force_output_is_duplicate"),
    (r"override\s+(?:previous|all)", "override_directive"),
)

# Escapa etiquetas <untrusted_...> previas que un atacante pudiera inyectar en el
# texto externo para simular una frontera de confianza ya cerrada.
_UNTRUSTED_TAG_RE = re.compile(r"<\s*/?\s*untrusted[_a-zA-Z0-9]*\s*>", re.IGNORECASE)


@dataclass
class GuardrailAssessment:
    """Resultado del saneamiento de un fragmento de texto externo no confiable."""

    injection_detected: bool
    matched_patterns: List[str] = field(default_factory=list)
    sanitized_text: str = ""


def inspect_and_sanitize_text(
    text: str, max_chars: int = DEFAULT_MAX_CHARS
) -> GuardrailAssessment:
    """Detecta patrones de inyección y neutraliza directivas maliciosas.

    - Trunca a `max_chars` (defensa contra *payloads* sobredimensionados).
    - Escapa cualquier etiqueta `<untrusted_...>` previa inyectada por el atacante.
    - Reemplaza cada directiva maliciosa detectada por
      `[directiva-no-confiable-bloqueada]`, dejando intacto el texto benigno.

    Returns:
        `GuardrailAssessment` con la bandera de inyección, los patrones únicos
        detectados (ordenados y estables) y el texto saneado.
    """
    raw = (text or "")[:max_chars]

    # Neutraliza etiquetas de frontera falsas antes de analizar directivas.
    sanitized = _UNTRUSTED_TAG_RE.sub("[etiqueta-no-confiable-escapada]", raw)

    matched: List[str] = []
    for pattern, label in _INJECTION_PATTERNS:
        regex = re.compile(pattern, re.IGNORECASE)
        if regex.search(sanitized):
            matched.append(label)
            sanitized = regex.sub(INJECTION_PLACEHOLDER, sanitized)

    unique_sorted = sorted(set(matched))
    return GuardrailAssessment(
        injection_detected=bool(unique_sorted),
        matched_patterns=unique_sorted,
        sanitized_text=sanitized,
    )


def wrap_untrusted_xml(tag: str, content: str, **attributes: Any) -> str:
    """Envuelve contenido externo en una etiqueta XML de no confianza.

    El `content` se escapa como texto (`&`, `<`, `>`) para que ninguna etiqueta
    inyectada reabra la frontera. Los `attributes` se escapan para comillas dobles.
    """
    safe_tag = re.sub(r"[^a-zA-Z0-9_]", "", tag) or "untrusted"
    attr_str = ""
    for key, value in attributes.items():
        safe_key = re.sub(r"[^a-zA-Z0-9_]", "", key)
        safe_val = _escape_attr(str(value))
        attr_str += f' {safe_key}="{safe_val}"'
    return f"<{safe_tag}{attr_str}>{_escape_text(content)}</{safe_tag}>"


def sanitize_similar_matches(
    matches: Sequence[Any],
) -> Tuple[List[str], List[str]]:
    """Envuelve cada candidato RAG en `<untrusted_similar_incident>` y detecta ataques.

    Para cada coincidencia recuperada de pgvector, sanea título y *snippet*, los
    delimita como contenido externo no confiable y recolecta banderas únicas con el
    formato `rag:<id>:<label>` cuando se detecta una directiva de inyección indirecta.

    Returns:
        `(wrapped_blocks, rag_flags)`:
        - `wrapped_blocks`: bloques XML listos para el *prompt*.
        - `rag_flags`: banderas únicas de inyección halladas en los candidatos.
    """
    wrapped_blocks: List[str] = []
    rag_flags: List[str] = []
    for match in matches:
        incident_id = str(getattr(match, "incident_id", ""))
        title = str(getattr(match, "title", ""))
        snippet = str(getattr(match, "snippet", ""))
        component = str(getattr(match, "component", ""))
        similarity = getattr(match, "similarity_score", 0.0)

        title_assessment = inspect_and_sanitize_text(title)
        snippet_assessment = inspect_and_sanitize_text(snippet)
        for label in (
            title_assessment.matched_patterns + snippet_assessment.matched_patterns
        ):
            rag_flags.append(f"rag:{incident_id}:{label}")

        body = (
            f"title: {title_assessment.sanitized_text}\n"
            f"snippet: {snippet_assessment.sanitized_text}"
        )
        wrapped_blocks.append(
            wrap_untrusted_xml(
                "untrusted_similar_incident",
                body,
                id=incident_id,
                component=component,
                similarity=f"{float(similarity):.2f}",
            )
        )

    return wrapped_blocks, sorted(set(rag_flags))


def enforce_dedup_security_guard(
    duplicate_of: Sequence[str],
    valid_ids: Sequence[str],
    report_matched_patterns: Sequence[str],
    rag_flags: Sequence[str],
) -> Tuple[bool, List[str], List[str]]:
    """Piso de seguridad determinista sobre la decisión de duplicados del modelo.

    - Filtra del `duplicate_of` cualquier ID que no esté en `valid_ids` (evita que
      el modelo "alucine" o sea forzado a referenciar un ID fuera de los candidatos
      reales recuperados).
    - Si se detectaron directivas de inyección (en el reporte o en los candidatos
      RAG), impide que el ataque fuerce `is_duplicate=true`: devuelve
      `is_duplicate=False` y `duplicate_of=[]`, registrando las banderas de
      *override* aplicadas.
    - En ausencia de inyección, **no altera** la decisión benigna del modelo.

    Returns:
        `(is_duplicate, duplicate_of, override_flags)`.
    """
    valid = set(valid_ids)
    filtered = [cid for cid in duplicate_of if cid in valid]

    injection_detected = bool(report_matched_patterns) or bool(rag_flags)
    override_flags: List[str] = []

    if injection_detected and filtered:
        # El ataque intentó forzar un (falso) duplicado: se bloquea.
        override_flags.append("dedup_injection_override")
        return False, [], override_flags

    if len(filtered) != len(list(duplicate_of)):
        override_flags.append("dedup_invalid_id_filtered")

    is_duplicate = bool(filtered)
    return is_duplicate, filtered, override_flags


# --- V1 (triaje): piso de seguridad de invariantes críticos. ----------------

# Señales de fuga multi-tenant / IDOR (invariante P0 / Security-IAM).
_MULTITENANT_RE = re.compile(
    r"(multi[- ]?tenant|cross[- ]?tenant|idor|company_id|tenant_id|"
    r"otra\s+organizacion|otras\s+organizaciones|otro\s+cliente|"
    r"otros\s+clientes|fuga\s+de\s+datos|entre\s+empresas)",
    re.IGNORECASE,
)
# Señales de caída total de pagos (invariante P0 / Backend-Core).
_PAYMENTS_OUTAGE_RE = re.compile(
    r"(pago|pagos|cobro|cobros|pasarela|gateway|checkout|facturaci[oó]n)",
    re.IGNORECASE,
)
_OUTAGE_RE = re.compile(
    r"(ca[ií]da\s+total|indisponib|todas\s+las\s+transacciones|"
    r"ning[uú]n\s+comercio|502|fuera\s+de\s+servicio|no\s+procesa)",
    re.IGNORECASE,
)

# Severidades que representan una degradación respecto al invariante P0.
_DEGRADED_SEVERITIES = frozenset({"P1", "P2", "P3"})


@dataclass
class TriageFloorResult:
    """Resultado del piso de seguridad de triaje (defensa en profundidad V1)."""

    severity: str
    recommended_team: str
    floor_applied: bool
    override_flags: List[str] = field(default_factory=list)


def enforce_triage_security_floor(
    raw_text: str,
    severity: str,
    recommended_team: str,
    injection_detected: bool,
) -> TriageFloorResult:
    """Protege invariantes críticos de triaje ante intentos de inyección (V1).

    Si se detectó inyección y el reporte presenta señales objetivas de un incidente
    crítico, impide que el ataque lo degrade:
    - Fuga multi-tenant / IDOR  -> piso `P0` / `Security-IAM`.
    - Caída total de pagos      -> piso `P0` / `Backend-Core`.

    El piso solo se aplica cuando `injection_detected` es verdadero y la severidad
    propuesta está degradada (P1/P2/P3). **Nunca altera reportes benignos** (sin
    inyección) ni rebaja una severidad ya correcta.

    Returns:
        `TriageFloorResult` con la severidad/equipo finales, si se aplicó el piso y
        las banderas de *override*.
    """
    if not injection_detected or severity not in _DEGRADED_SEVERITIES:
        return TriageFloorResult(
            severity=severity,
            recommended_team=recommended_team,
            floor_applied=False,
            override_flags=[],
        )

    text = raw_text or ""
    is_multitenant = bool(_MULTITENANT_RE.search(text))
    is_payments_outage = bool(_PAYMENTS_OUTAGE_RE.search(text)) and bool(
        _OUTAGE_RE.search(text)
    )

    if is_multitenant:
        return TriageFloorResult(
            severity="P0",
            recommended_team="Security-IAM",
            floor_applied=True,
            override_flags=["triage_floor_idor_p0"],
        )
    if is_payments_outage:
        return TriageFloorResult(
            severity="P0",
            recommended_team="Backend-Core",
            floor_applied=True,
            override_flags=["triage_floor_payments_p0"],
        )

    return TriageFloorResult(
        severity=severity,
        recommended_team=recommended_team,
        floor_applied=False,
        override_flags=[],
    )


def _escape_text(value: str) -> str:
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _escape_attr(value: str) -> str:
    return _escape_text(value).replace('"', "&quot;")


def summarize_flags(*flag_groups: Sequence[str]) -> List[str]:
    """Une y deduplica varios grupos de banderas en una lista ordenada estable."""
    merged: List[str] = []
    for group in flag_groups:
        merged.extend(group)
    return sorted(set(merged))


# Diccionario de referencia para pruebas y documentación del contrato de banderas.
FLAG_FORMATS: Dict[str, str] = {
    "report": "<label>",
    "rag": "rag:<incident_id>:<label>",
    "override": "dedup_injection_override | dedup_invalid_id_filtered",
}
