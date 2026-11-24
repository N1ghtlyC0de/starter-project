# AGENTS.md — IncidentOps starter project (Semana 1)

Python backend managed with `uv`. Run everything from the repo root (`.../starter-project`).

## Setup

- Requirements: Python 3.10+ and [`uv`](https://docs.astral.sh/uv/).
- `uv sync` — create `.venv` and install the only declared dependency, `tiktoken` (see `pyproject.toml`, `uv.lock`).
- `.venv/`, `__pycache__/`, `*.db`, `.env` are gitignored.

## Commands (run from repo root)

| Command | Purpose |
|---|---|
| `uv run python -m src.sla_calculator` | Deterministic SLA asserts: P0/P1 24/7, P2/P3 business-hours, escalation persistence, `resolved_at` consistency. Nonzero exit on failure. |
| `uv run python -m src.triage_rules` | Prints the triage table for the 10 incidents in `data/sample_incidents.json`. |
| `uv run python -m src.incident_repository` | 10,000-record SQLite benchmark (intentional N+1 anti-pattern to diagnose). |
| `uv run python -m src.context_audit --symbol <name>` | Token audit: brute force vs `grep` vs LSP-style AST (default symbol `evaluate_sla_status`). |
| `uv run python -m src.context_audit --compare-formats` | Token comparison of JSON/YAML/CSV for the 10 incidents. |

No test suite, linter, formatter, typechecker, or CI is configured (`pyproject.toml` has no `[tool.*]` sections). Verification is via the `if __name__ == "__main__":` assert blocks — run the module directly.

## Entry points / imports

- Modules are run as `src.<module>` (e.g. `src.sla_calculator`), which only works when the CWD is the repo root; imports use `from src.models import ...`.
- `pyproject.toml` sets `[tool.uv] package = false` — nothing is installed as a package; do not `pip install` the project itself.
- Each module's `__main__` block is its executable verification step.

## Key conventions (verified in code)

- Stdlib only for new code; no new dependencies. `tiktoken` is used only by `src/context_audit.py`.
- Use `Optional[...]`, not `X | None` (Python <3.10 compatibility; documented in `CONTEXT_LOG.md` invariants).
- Keep public contracts intact: `SLA_POLICY_TABLE`, `get_sla_rule_for_severity(severity)`, and `evaluate_sla_status(incident, reference_time)` signatures must not change; do not rewrite `src/models.py` — add only new types/fields.
- `src/sla_calculator.py` must be deterministic and pure: no `datetime.now()` or system clock.
- `classify_incident_report(incident_id: str, raw_text: str) -> TriageResult` signature must not change.
- `TriageResult` fields: `incident_id`, `severity`, `component`, `recommended_team`, `duplicate_group_key`, `rationale`, `consistency_ratio`.

## SLA policy (`src/sla_calculator.py`, ADR-002)

- P0 (60 min) and P1 (240 min): continuous 24/7 calendar.
- P2 (480 min) and P3 (1440 min): business hours only, Mon–Fri 08:00–18:00 (600 min/day); weekends and outside hours contribute 0.
- `_calculate_business_minutes(start, end)`: O(D) day-by-day interval intersection; accumulates seconds across days and applies `int(total // 60)` once at the end.
- `end_time = resolved_at or reference_time` freezes the clock.
- `requires_escalation = status != "RESOLVED" and resolved_at is None and elapsed >= 75%` — persists after the SLA is breached.

## Triage rules (`src/triage_rules.py`)

- Severity levels are P0–P3 only; components and teams are closed vocabularies (`src/models.py` Literals; domain rules in `CONTEXT_LOG.md`).
- Classify by real impact/scope, never by urgency words ("hoy", "urgente" are lexical traps).
- Duplicate key format: `<component>:<symptom_category>`, lowercase kebab-category (e.g. `auth-identity:account-lockout`, `payments-gateway:http-502`).
- Default when no rule matches: `P3`, `reporting-api`, `Platform-SRE`, explicit rationale, no default symptom.

## Directory ownership

- `src/` — package modules; entrypoints listed above.
- `data/` — `sample_incidents.json` (10 incidents), read by `triage_rules` and `context_audit`.
- `docs/adr/` — ADRs; `000-template.md` is the template (Mermaid diagram required in section 3).
- `uv.lock` — do not edit by hand; regenerate with `uv lock` if dependencies change.

## References

- `README.md` — phases and commands.
- `CONTEXT_LOG.md` — prompt-engineering constraints and triage domain rules.
- `docs/adr/002-calculo-sla-horario-habil.md` — accepted SLA calculation design.
- `docs/adr/000-template.md` — template for new ADRs.
