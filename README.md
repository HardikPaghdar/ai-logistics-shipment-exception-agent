# AI Logistics Shipment Exception Resolution Agent

![Python CI](https://github.com/HardikPaghdar/ai-logistics-shipment-exception-agent/actions/workflows/ci.yml/badge.svg)

A case-study prototype for logistics shipment exception resolution using explainable rules, evidence records, priority scoring and human-approved action drafts.

> Synthetic demonstration, not a deployed client solution. No live LLM or external integration is required.

## Dashboard preview

![Illustrative dashboard](docs/screenshots/dashboard-preview.svg)

Illustrative SVG, not a screenshot of a running UI. The runnable interface is FastAPI Swagger UI.

## Business scenario

Logistics teams need to detect overdue shipments, stale tracking scans and carrier exceptions, then prepare recovery recommendations and customer updates.

See the [case study and proposed pilot metrics](docs/case-study.md).

## Architecture and workflow

![Architecture](docs/architecture.svg)

```mermaid
flowchart LR
 A[Synthetic records] --> B[Evidence checks]
 B --> C[Priority scoring]
 C --> D[Action draft]
 D --> E{Human review}
 E -->|Approve| F[Approved record]
 E -->|Reject| G[Rejected record]
```

## Quick start

Python 3.11 or later.

```bash
git clone https://github.com/HardikPaghdar/ai-logistics-shipment-exception-agent.git
cd ai-logistics-shipment-exception-agent
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

## API walkthrough

```bash
curl http://127.0.0.1:8000/api/queue
curl http://127.0.0.1:8000/api/records/SH-101
curl -X POST http://127.0.0.1:8000/api/records/SH-101/actions
curl -X POST http://127.0.0.1:8000/api/actions/ACTION_ID/decision -H 'Content-Type: application/json' -d '{"decision":"approved","reviewer":"Demo lead"}'
curl http://127.0.0.1:8000/api/actions
```

Replace ACTION_ID with the returned action ID. Approval records a decision only.

## Decision logic

Priority adds 25 points per overdue day, 25 for a stale scan, 35 for a carrier exception and 20 for critical shipments, capped at 100. Delivered shipments score zero. Sample date: 2026-12-04.

## Project structure

- app/main.py — API and decision rules
- app/data.json — synthetic records
- tests/test_api.py — API tests
- docs/ — case study, architecture and preview
- .github/workflows/ci.yml — Python 3.11/3.12 tests
- Dockerfile and pyproject.toml

## Tests and Docker

```bash
pytest -q
docker build -t ai-logistics-shipment-exception-agent .
docker run --rm -p 8000:8000 ai-logistics-shipment-exception-agent
```

## Limitations and extensions

Rules are deterministic; no LLM, live integrations, authentication or persistent storage. Approval state resets on restart. No live carrier feeds, rerouting, actual messages or predictive ETA. Future extensions include structured LLM extraction, persistent audit records, access controls and integration adapters.

## Related projects

- [Related portfolio project](https://github.com/HardikPaghdar/field-service-dispatch-ai-agent)
- [AI Agent Sandbox & Governance](https://github.com/HardikPaghdar/ai-agent-sandbox-governance)
- [Portfolio](https://hardikpaghdar.netlify.app/)
