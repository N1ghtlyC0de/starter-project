"""Motor determinista de clasificación y enrutamiento de incidentes (IncidentOps).

NOTA PEDAGÓGICA (Semana 1 — Enfoque 100% AI for Software Engineering):
Este módulo implementa las reglas de negocio para clasificar reportes entrantes y
asignarlos a un equipo de ingeniería (`Backend-Core`, `Platform-SRE`, `Data-DBA`,
`Security-IAM`).

Actualmente presenta deuda técnica que los estudiantes diagnosticarán y refactorizarán
asistidos por IA (usando Context Engineering, Few-Shot, Chain-of-Thought y Self-Consistency):
1. Clasificación frágil con cadenas `if/elif` acopladas y sensibles a palabras aisladas
   (p. ej., cualquier mensaje con la palabra "hoy" se clasifica erróneamente como `P0`).
2. No asigna el equipo responsable (`recommended_team`) ni genera una clave de
   correlación (`duplicate_group_key`) para detectar incidentes repetidos del mismo
   componente.
"""

import json
from pathlib import Path
import re
from typing import Dict, List, Optional, Tuple
import unicodedata

from src.domain.models import ComponentName, SeverityLevel, TeamName, TriageResult

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
SAMPLE_DATA_PATH = PROJECT_ROOT / "data" / "sample_incidents.json"


def _normalize_text(text: str) -> str:
    """Convierte a minúsculas y elimina marcas diacríticas manteniendo ñ."""
    lowered = text.lower()
    decomposed = unicodedata.normalize("NFD", lowered)
    return "".join(
        ch for ch in decomposed if unicodedata.category(ch) != "Mn"
    )


def _extract_percentage(norm_text: str) -> Optional[int]:
    """Extrae el mayor porcentaje entero mencionado en el texto."""
    matches = re.findall(r"\b(\d{1,3})\s*%", norm_text)
    if not matches:
        return None
    return max(int(val) for val in matches)


def _detect_service_component(norm_text: str) -> ComponentName:
    """Identifica el componente técnico afectado cuando hay exposición de datos."""
    if re.search(r"\b(reporte|reportes|factura|facturas|pdf|exporta\w*|dashboard|listado)\b", norm_text):
        return "reporting-api"
    if re.search(r"\b(pago|pagos|cobro|cobros|pasarela|gateway|tarjeta\w*)\b", norm_text):
        return "payments-gateway"
    if re.search(r"\b(cuenta\w*|login|sso|sesion\w*|usuario\w*|autentica\w*)\b", norm_text):
        return "auth-identity"
    if re.search(r"\b(postgresql|postgres|base de datos|bd|pool|conexiones)\b", norm_text):
        return "database-cluster"
    if re.search(r"\b(certificado\w*|tls|ssl)\b", norm_text):
        return "infra-certificates"
    return "reporting-api"


def _evaluate_rules(
    norm_text: str,
) -> Tuple[SeverityLevel, ComponentName, TeamName, str, str]:
    """Evalúa reglas de triaje por precedencia de riesgo, alcance y dominio."""
    # 1. Precedencia de objeto de solicitud: cambios cosméticos de UI
    has_ui_element = bool(
        re.search(r"\b(boton\w*|icono\w*|interfaz|pantalla|pestana|ui|css|fuente|texto|posicion)\b", norm_text)
    )
    has_cosmetic_intent = bool(
        re.search(
            r"\b(cambiar\s+el\s+color|color\s+del|verde|azul|rojo|gris|oscuro|claro|resalta\w*|estetic\w*|cosmetic\w*|visual\w*)\b",
            norm_text,
        )
    )
    if has_ui_element and has_cosmetic_intent:
        return (
            "P3",
            "frontend-ui",
            "Backend-Core",
            "frontend-ui:cosmetic-ui-change",
            "Solicitud de ajuste visual/cosmético en interfaz sin impacto operativo ni degradación de servicio.",
        )

    # 2. Brecha de seguridad / exposición de datos entre organizaciones (P0)
    has_cross_tenant = bool(
        re.search(
            r"\b(otra\s+organizacion|otras\s+organizaciones|otro\s+cliente|otros\s+clientes|cross[- ]?tenant|company_id|tenant_id|fuga\s+de\s+datos)\b",
            norm_text,
        )
    )
    has_unauthorized_access = bool(
        re.search(
            r"\b(visualizar|acceder|ver|exponer|expone|pertenecientes\s+a)\b",
            norm_text,
        )
    )
    if has_cross_tenant and has_unauthorized_access:
        exposed_component = _detect_service_component(norm_text)
        return (
            "P0",
            exposed_component,
            "Security-IAM",
            f"{exposed_component}:cross-tenant-data-exposure",
            f"Exposición activa de datos entre organizaciones detectada en {exposed_component}; requiere contención inmediata.",
        )

    # 3. Indisponibilidad global de pagos con HTTP 502 (P0)
    has_payments = bool(
        re.search(r"\b(pago\w*|cobro\w*|pasarela\w*|gateway\w*|tarjeta\w*|carrito)\b", norm_text)
    )
    has_502 = bool(re.search(r"\b502\b", norm_text))
    has_global_outage = bool(
        re.search(r"\b(todas|todos|ningun\w*|cayo|caida|indisponib\w*|error\s+502)\b", norm_text)
    )
    if has_payments and has_502 and has_global_outage:
        return (
            "P0",
            "payments-gateway",
            "Backend-Core",
            "payments-gateway:http-502",
            "Indisponibilidad crítica de pagos con error HTTP 502 afectando transacciones de clientes.",
        )

    # 4. Saturación severa de pool de conexiones en base de datos >90% (P1)
    has_db = bool(
        re.search(r"\b(postgresql|postgres|base\s+de\s+datos|nodo\s+primario|pool\s+de\s+conexiones|conexiones)\b", norm_text)
    )
    usage_pct = _extract_percentage(norm_text)
    has_saturation = bool(
        re.search(r"\b(saturacion|saturado|timeout\w*|pool)\b", norm_text)
    )
    if has_db and ((usage_pct is not None and usage_pct > 90) or has_saturation):
        pct_detail = f" ({usage_pct}% de uso)" if usage_pct is not None else ""
        return (
            "P1",
            "database-cluster",
            "Data-DBA",
            "database-cluster:connection-pool-saturation",
            f"Degradación severa en cluster de base de datos por saturación de conexiones{pct_detail} con riesgo de caída.",
        )

    # 5. Bloqueo operativo de cuenta individual (P2 - ignora palabras de prisa)
    has_auth_entity = bool(
        re.search(r"\b(cuenta\w*|usuario\w*|acceder|ingresar|inicio\s+de\s+sesion|login)\b", norm_text)
    )
    has_lockout = bool(
        re.search(r"\b(bloquead[oa]s?|bloqueo\w*|intentos)\b", norm_text)
    )
    is_global_auth = bool(
        re.search(r"\b(nadie|todos\s+los\s+usuarios|toda\s+la\s+empresa)\b", norm_text)
    )
    if has_auth_entity and has_lockout and not is_global_auth:
        return (
            "P2",
            "auth-identity",
            "Security-IAM",
            "auth-identity:account-lockout",
            "Bloqueo operativo de cuenta individual; el servicio de autenticación permanece disponible globalmente.",
        )

    # 6. Degradación de latencia en exportaciones o consultas con alto volumen (P2)
    has_slowness = bool(
        re.search(r"\b(lent[oa]s?|lentitud|tarda\w*|segundos|pensando|demora\w*)\b", norm_text)
    )
    has_export = bool(
        re.search(r"\b(exportacion\w*|exportar|excel|csv|descarga\w*)\b", norm_text)
    )
    has_reporting_or_volume = bool(
        re.search(
            r"\b(reporte\w*|dashboard\w*|listado\w*|historial\w*|registros|ordenes|10[.,]?000|volumen)\b",
            norm_text,
        )
    )
    if has_slowness and has_export and not has_reporting_or_volume:
        return (
            "P2",
            "reporting-api",
            "Data-DBA",
            "reporting-api:slow-export",
            "Degradación de rendimiento en generación/descarga de exportación sin caída del servicio.",
        )
    if has_slowness and (has_reporting_or_volume or has_export):
        return (
            "P2",
            "reporting-api",
            "Data-DBA",
            "reporting-api:slow-large-dataset",
            "Degradación moderada de latencia en consultas o reportes asociados a alto volumen de datos.",
        )

    # 7. Mantenimiento / vencimiento de certificados TLS (P3)
    has_cert = bool(re.search(r"\b(certificado\w*|tls|ssl)\b", norm_text))
    has_expiry_or_maint = bool(
        re.search(r"\b(venc\w*|expir\w*|rotacion\w*|renovacion\w*|staging|no\s+productivo|sprint)\b", norm_text)
    )
    if has_cert and has_expiry_or_maint:
        return (
            "P3",
            "infra-certificates",
            "Platform-SRE",
            "infra-certificates:certificate-expiry",
            "Mantenimiento preventivo por próximo vencimiento de certificado TLS en entorno controlado.",
        )

    # 8. Sin coincidencia explícita
    return (
        "P3",
        "reporting-api",
        "Platform-SRE",
        "",
        "Sin coincidencia con reglas de impacto conocidas; asignado por defecto a reporting-api (P3) para revisión de Platform-SRE.",
    )


def classify_incident_report(incident_id: str, raw_text: str) -> TriageResult:
    """Clasifica un reporte de incidente evaluando impacto real, alcance y seguridad."""
    norm_text = _normalize_text(raw_text)
    severity, component, recommended_team, duplicate_group_key, rationale = _evaluate_rules(
        norm_text
    )

    return TriageResult(
        incident_id=incident_id,
        severity=severity,
        component=component,
        recommended_team=recommended_team,
        duplicate_group_key=duplicate_group_key,
        rationale=rationale,
    )


def _run_triage_audit() -> None:
    """Ejecuta el motor actualizado sobre los 10 incidentes de prueba."""
    incidents: List[Dict[str, str]] = json.loads(SAMPLE_DATA_PATH.read_text(encoding="utf-8"))

    print("=== Auditoría del Motor de Triaje Actualizado (`src/triage_rules.py`) ===")
    header = (
        f"{'ID':<10} | {'Sev.':<5} | {'Componente':<20} | "
        f"{'Equipo':<14} | {'Grupo Duplicados':<42} | {'Extracto del Reporte'}"
    )
    print(header)
    print("-" * len(header))

    for item in incidents:
        result = classify_incident_report(item["id"], item["raw_text"])
        snippet = (
            item["raw_text"][:35] + "..."
            if len(item["raw_text"]) > 35
            else item["raw_text"]
        )
        print(
            f"{result.incident_id:<10} | {result.severity:<5} | "
            f"{result.component:<20} | {result.recommended_team:<14} | "
            f"{result.duplicate_group_key:<42} | {snippet}"
        )
    print("-" * len(header))


if __name__ == "__main__":
    _run_triage_audit()

