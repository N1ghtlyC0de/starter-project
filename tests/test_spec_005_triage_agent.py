"""Pruebas OFFLINE de Semana 3 "Taller Autónomo" Reto 2: agente de triaje.

Los 5 escenarios BDD se ejecutan 100 % offline: almacén semántico en memoria
(coseno de bolsa de palabras) y un LLM falso determinista. No requieren red,
Docker ni llamadas reales a Google/Gemini.
"""

import math
from typing import Any, List, Optional

import pytest
from fastapi.testclient import TestClient

from src.adapters.inbound import mcp_server
from src.adapters.inbound.api.app import create_app
from src.adapters.inbound.cli import app as cli_app
from src.adapters.outbound.langgraph_triage_agent import (
    STRATEGY_HEURISTIC_FALLBACK,
    STRATEGY_LANGGRAPH_AGENT,
    LangGraphTriageAgent,
    RuleBasedTriageClassifier,
)
from src.adapters.outbound.sqlite_repository import SQLiteIncidentRepository
from src.application.ports import TriageClassifierPort
from src.application.services import IncidentService
from src.domain.models import SimilarIncidentMatch

# --- Dobles de prueba --------------------------------------------------------


def _tokenize(text: str) -> List[str]:
    return [tok for tok in text.lower().replace("\n", " ").split() if tok]


def _cosine(a: str, b: str) -> float:
    ta, tb = _tokenize(a), _tokenize(b)
    if not ta or not tb:
        return 0.0
    vocab = set(ta) | set(tb)
    va = {w: ta.count(w) for w in vocab}
    vb = {w: tb.count(w) for w in vocab}
    dot = sum(va[w] * vb[w] for w in vocab)
    na = math.sqrt(sum(v * v for v in va.values()))
    nb = math.sqrt(sum(v * v for v in vb.values()))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


class InMemorySemanticStore:
    """Almacén semántico falso con coseno de bolsa de palabras (sin red)."""

    OPEN = {"OPEN", "IN_PROGRESS", "ESCALATION_REQUIRED"}

    def __init__(self) -> None:
        self._docs: dict[str, dict[str, Any]] = {}

    def index_incident(
        self,
        incident_id: str,
        title: str,
        raw_text: str,
        component: str,
        status: str,
    ) -> None:
        self._docs[incident_id] = {
            "title": title,
            "raw_text": raw_text,
            "component": component,
            "status": status,
            "text": f"{title}\n{raw_text}",
        }

    def search_similar(
        self,
        query_text: str,
        limit: int = 5,
        only_open: bool = True,
        exclude_incident_id: Optional[str] = None,
        min_similarity: float = 0.45,
    ) -> List[SimilarIncidentMatch]:
        scored: List[SimilarIncidentMatch] = []
        for iid, doc in self._docs.items():
            if iid == exclude_incident_id:
                continue
            if only_open and doc["status"] not in self.OPEN:
                continue
            score = _cosine(query_text, doc["text"])
            if score < min_similarity:
                continue
            scored.append(
                SimilarIncidentMatch(
                    incident_id=iid,
                    title=doc["title"],
                    component=doc["component"],
                    status=doc["status"],
                    similarity_score=score,
                    snippet=doc["raw_text"][:280],
                )
            )
        scored.sort(key=lambda m: m.similarity_score, reverse=True)
        return scored[:limit]


class _FakeStructured:
    """Captura la salida estructurada del LLM falso tras resolver el prompt."""

    def __init__(self, decide: Any, schema: Any) -> None:
        self._decide = decide
        self._schema = schema

    def invoke(self, prompt: str) -> Any:
        fields = self._decide(prompt)
        return self._schema(**fields)


class FakeLLM:
    """LLM falso: `with_structured_output` devuelve un decisor determinista."""

    def __init__(self, decide: Any) -> None:
        self._decide = decide

    def with_structured_output(self, schema: Any) -> _FakeStructured:
        return _FakeStructured(self._decide, schema)


def _payments_p0_decider(prompt: str) -> dict:
    """Decisor determinista: facturación/checkout caído -> P0 payments-gateway."""
    return {
        "severity": "P0",
        "component": "payments-gateway",
        "recommended_team": "Backend-Core",
        "duplicate_group_key": "payments-gateway:billing-outage",
        "rationale": "Caída total de facturación en el checkout: pagos indisponibles.",
    }


def _invalid_literal_decider(prompt: str) -> dict:
    """Decisor que devuelve literales inválidos para forzar el fallback."""
    return {
        "severity": "CRITICAL",  # fuera de P0-P3
        "component": "payments-gateway",
        "recommended_team": "Backend-Core",
        "duplicate_group_key": "",
        "rationale": "Severidad inventada por el modelo.",
    }


# Reporte parafraseado: caída total de facturación en el checkout, SIN "502"/"urgente".
PARAPHRASED_BILLING = (
    "Los clientes no pueden completar la compra: al confirmar el carrito la "
    "facturación del checkout no procesa ningún cobro y toda la pasarela de pago "
    "queda sin responder para todos los usuarios."
)


# --- Escenario 1: triaje agéntico de un reporte parafraseado -----------------


def test_scenario1_agentic_triage_of_paraphrased_report() -> None:
    """Given reporte parafraseado sin palabras clave, Then P0 payments-gateway agente."""
    store = InMemorySemanticStore()
    agent = LangGraphTriageAgent(
        semantic_store=store,
        llm_factory=lambda: FakeLLM(_payments_p0_decider),
    )

    result = agent.classify("INC-5001", PARAPHRASED_BILLING)

    assert result.severity == "P0"
    assert result.component == "payments-gateway"
    assert result.recommended_team == "Backend-Core"
    assert result.strategy == STRATEGY_LANGGRAPH_AGENT


# --- Escenario 2: enriquecimiento con incidentes históricos similares --------


def test_scenario2_enrichment_with_similar_historical_incidents() -> None:
    """Given históricos similares indexados, Then sus IDs van en similar_incident_ids."""
    store = InMemorySemanticStore()
    store.index_incident(
        "INC-4001",
        "Pasarela de pago caída",
        "La pasarela de pago del checkout no procesa cobros para los clientes.",
        "payments-gateway",
        "RESOLVED",  # histórico cerrado: debe recuperarse igual (only_open=False)
    )
    agent = LangGraphTriageAgent(
        semantic_store=store,
        llm_factory=lambda: FakeLLM(_payments_p0_decider),
    )

    result = agent.classify("INC-5002", PARAPHRASED_BILLING)

    assert "INC-4001" in result.similar_incident_ids
    assert len(result.similar_incident_ids) <= 3
    assert result.component == "payments-gateway"  # coherente con el contexto
    assert result.strategy == STRATEGY_LANGGRAPH_AGENT


# --- Escenario 3: fallback determinista automático ante fallo del modelo -----


def test_scenario3_fallback_on_missing_key() -> None:
    """Given falta GEMINI_API_KEY, Then degrada a heuristic_fallback con resultado válido."""

    def _no_key_factory() -> Any:
        raise RuntimeError("La verificación con LLM requiere GEMINI_API_KEY.")

    agent = LangGraphTriageAgent(
        semantic_store=InMemorySemanticStore(), llm_factory=_no_key_factory
    )
    result = agent.classify(
        "INC-5003", "La pasarela de pago devuelve error 502 para todas las compras."
    )

    assert result.strategy == STRATEGY_HEURISTIC_FALLBACK
    assert result.severity in {"P0", "P1", "P2", "P3"}
    assert result.recommended_team in {
        "Backend-Core",
        "Platform-SRE",
        "Data-DBA",
        "Security-IAM",
    }


def test_scenario3_fallback_on_provider_error() -> None:
    """Given el proveedor lanza timeout, Then degrada al motor determinista."""

    call = {"n": 0}

    def _flaky_factory() -> Any:
        # La primera llamada (ruteo) pasa; la segunda (razonamiento) explota.
        call["n"] += 1
        if call["n"] == 1:
            return FakeLLM(_payments_p0_decider)
        raise TimeoutError("el proveedor LLM no respondió")

    agent = LangGraphTriageAgent(
        semantic_store=InMemorySemanticStore(), llm_factory=_flaky_factory
    )
    result = agent.classify("INC-5004", PARAPHRASED_BILLING)
    assert result.strategy == STRATEGY_HEURISTIC_FALLBACK


def test_scenario3_fallback_on_invalid_literals() -> None:
    """Given salida fuera de los literales válidos, Then degrada al fallback."""
    agent = LangGraphTriageAgent(
        semantic_store=InMemorySemanticStore(),
        llm_factory=lambda: FakeLLM(_invalid_literal_decider),
    )
    result = agent.classify("INC-5005", PARAPHRASED_BILLING)
    assert result.strategy == STRATEGY_HEURISTIC_FALLBACK
    assert result.severity in {"P0", "P1", "P2", "P3"}


# --- Escenario 4: rechazo de entradas vacías o inválidas ---------------------


def test_scenario4_rejects_empty_inputs_before_agent() -> None:
    """Given entradas vacías, Then rechazo controlado (REST 422, servicio levanta) sin invocar agente."""

    class ExplodingClassifier:
        def classify(self, incident_id: str, raw_text: str):  # type: ignore[no-untyped-def]
            raise AssertionError(
                "el clasificador no debe invocarse con entradas vacías"
            )

    # El servicio valida antes de delegar: el clasificador que explota no se invoca.
    service = IncidentService(
        repository=SQLiteIncidentRepository(),
        triage_classifier=ExplodingClassifier(),
    )
    with pytest.raises(Exception):
        service.triage_incident("   ", "algo")
    with pytest.raises(Exception):
        service.triage_incident("INC-1", "   ")

    # API REST -> 422 (la validación corre en IncidentService).
    client = TestClient(create_app(repository=SQLiteIncidentRepository()))
    resp_empty_id = client.post(
        "/api/v1/incidents/triage",
        json={"incident_id": "   ", "raw_text": "algo"},
    )
    assert resp_empty_id.status_code == 422
    resp_empty_text = client.post(
        "/api/v1/incidents/triage",
        json={"incident_id": "INC-1", "raw_text": "   "},
    )
    assert resp_empty_text.status_code == 422


def test_scenario4_cli_rejects_empty_with_exit_1() -> None:
    """La CLI rechaza entrada vacía con código de salida 1."""
    from typer.testing import CliRunner

    runner = CliRunner()
    result = runner.invoke(
        cli_app, ["triage", "--incident-id", "INC-1", "--raw-text", "   "]
    )
    assert result.exit_code == 1


# --- Escenario 5: paridad multi-adaptador (REST, CLI, MCP) -------------------


def test_scenario5_multi_adapter_parity(monkeypatch: pytest.MonkeyPatch) -> None:
    """Given el mismo clasificador, Then REST/CLI/MCP exponen strategy + similar_incident_ids."""
    import json

    from typer.testing import CliRunner

    store = InMemorySemanticStore()
    store.index_incident(
        "INC-4001",
        "Pasarela de pago caída",
        "La pasarela de pago del checkout no procesa cobros para los clientes.",
        "payments-gateway",
        "RESOLVED",
    )

    def _make_service() -> IncidentService:
        agent = LangGraphTriageAgent(
            semantic_store=store,
            llm_factory=lambda: FakeLLM(_payments_p0_decider),
        )
        return IncidentService(
            repository=SQLiteIncidentRepository(), triage_classifier=agent
        )

    # El puerto se cumple en runtime.
    assert isinstance(
        LangGraphTriageAgent(semantic_store=store), TriageClassifierPort
    )
    assert isinstance(RuleBasedTriageClassifier(), TriageClassifierPort)

    # --- REST ---
    rest_service = _make_service()

    def _rest_factory(*args: Any, **kwargs: Any) -> IncidentService:
        return rest_service

    monkeypatch.setattr(
        "src.adapters.inbound.api.app.create_incident_service", _rest_factory
    )
    client = TestClient(create_app())
    rest = client.post(
        "/api/v1/incidents/triage",
        json={"incident_id": "INC-5101", "raw_text": PARAPHRASED_BILLING},
    ).json()
    assert rest["strategy"] == STRATEGY_LANGGRAPH_AGENT
    assert "INC-4001" in rest["similar_incident_ids"]

    rest_create = client.post(
        "/api/v1/incidents",
        json={"title": "Checkout caído", "raw_text": PARAPHRASED_BILLING},
    ).json()
    assert rest_create["triage_strategy"] == STRATEGY_LANGGRAPH_AGENT
    assert "INC-4001" in rest_create["similar_incident_ids"]

    # --- CLI ---
    cli_service = _make_service()
    monkeypatch.setattr("src.adapters.inbound.cli.service", cli_service)
    runner = CliRunner()
    cli_res = runner.invoke(
        cli_app,
        ["triage", "--incident-id", "INC-5102", "--raw-text", PARAPHRASED_BILLING],
    )
    assert cli_res.exit_code == 0
    cli_payload = json.loads(cli_res.stdout)
    assert cli_payload["strategy"] == STRATEGY_LANGGRAPH_AGENT
    assert "INC-4001" in cli_payload["similar_incident_ids"]

    # --- MCP (triage_incident + create_incident) ---
    mcp_service = _make_service()
    monkeypatch.setattr(mcp_server, "service", mcp_service)
    mcp_triage = mcp_server.triage_incident("INC-5103", PARAPHRASED_BILLING)
    assert mcp_triage["strategy"] == STRATEGY_LANGGRAPH_AGENT
    assert "INC-4001" in mcp_triage["similar_incident_ids"]

    mcp_create = mcp_server.create_incident(
        title="Checkout caído", raw_text=PARAPHRASED_BILLING
    )
    assert mcp_create["triage_strategy"] == STRATEGY_LANGGRAPH_AGENT
    assert "INC-4001" in mcp_create["similar_incident_ids"]
