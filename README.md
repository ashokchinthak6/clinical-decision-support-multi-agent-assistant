# Clinical Decision Support Multi-Agent Assistant

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688)](https://fastapi.tiangolo.com/)
[![FHIR R4](https://img.shields.io/badge/FHIR-R4-E34A33)](https://hl7.org/fhir/R4/)
[![CDS Hooks](https://img.shields.io/badge/CDS-Hooks-277D74)](https://cds-hooks.org/specification/current/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A clinician-facing portfolio demonstration that coordinates specialist agents
to normalize a synthetic chart, identify medication and laboratory safety
signals, retrieve curated primary evidence, draft review actions, and require
explicit clinician attestation before a case can leave review status.

> **Safety boundary:** This software is educational and uses synthetic data. It
> is not a medical device, does not diagnose, prescribe, triage, recommend
> treatment, or replace professional judgment. Do not use it with real patient
> data or in clinical care.

## What it demonstrates

- Supervisor-orchestrated clinical summary, medication safety, risk escalation,
  evidence retrieval, and care-plan draft agents.
- FHIR R4-style Patient, Condition, MedicationStatement, Observation, and
  Bundle representations.
- CDS Hooks discovery and `patient-view` service returning evidence-linked
  cards.
- FastMCP tools for synthetic chart access, curated evidence search, and
  clinician-review draft creation.
- Deterministic safety checks with no hidden model call or cloud credential.
- Token-protected clinician accept/return workflow and append-only audit log.
- Responsive React clinician dashboard, FastAPI, Docker, and CI.

## Architecture

```mermaid
flowchart TD
    UI[React clinician workspace] --> API[FastAPI gateway]
    EHR[EHR demo] --> CDS[CDS Hooks patient-view]
    CDS --> API
    API --> S[Supervisor agent]
    S --> C[Chart summary]
    S --> M[Medication safety]
    S --> R[Risk escalation]
    S --> G[Evidence retrieval]
    S --> P[Action draft]
    C --> F[FHIR-style synthetic data]
    M --> F
    R --> F
    G --> K[Curated primary sources]
    P --> H[Clinician attestation]
    API --> A[Audit events]
```

## Agent responsibilities

| Agent | Responsibility | Guardrail |
|---|---|---|
| Supervisor | Runs specialists and assembles one review case | Cannot accept or execute clinical actions |
| Clinical Summary | Normalizes the synthetic chart | Uses masked identifiers and read-only data |
| Medication Safety | Detects predefined medication and lab review patterns | Produces verification prompts, not dosing advice |
| Risk & Escalation | Flags supplied out-of-range results and urgent phrases | Routes to human policy; does not triage |
| Evidence Retrieval | Matches a small curated source list | Shows source, organization, URL, and review date |
| Care Plan Draft | Creates clinician-owned review steps | Every action remains pending until attested |

## Quick start

### Requirements

- Python 3.11+
- [`uv`](https://docs.astral.sh/uv/)
- Node.js 20+

### Docker

```bash
git clone https://github.com/ashokchinthak6/clinical-decision-support-multi-agent-assistant.git
cd clinical-decision-support-multi-agent-assistant
cp .env.example .env
docker compose up --build
```

Open `http://localhost:5173`. FastAPI documentation is available at
`http://localhost:8000/docs`.

### Local development

Terminal 1:

```bash
cd backend
uv sync --all-groups
uv run uvicorn app.main:app --reload --port 8000
```

Terminal 2:

```bash
cd frontend
npm install
npm run dev
```

### MCP server

```bash
cd backend
uv run python -m app.mcp_server
```

The streamable HTTP MCP endpoint is `http://localhost:8001/mcp`.

## API examples

Create a clinician-review draft:

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"patient_id":"patient-001","question":"Review warfarin and INR safety"}'
```

CDS Hooks discovery:

```bash
curl http://localhost:8000/cds-services
```

Invoke the synthetic `patient-view` hook:

```bash
curl -X POST http://localhost:8000/cds-services/clinical-chart-review \
  -H "Content-Type: application/json" \
  -d '{"hook":"patient-view","hookInstance":"demo-001","context":{"patientId":"patient-001"}}'
```

## Clinical safety design

- Only synthetic records are included; masked MRNs are visibly non-production.
- Agents never write orders, change medications, calculate doses, or recommend
  treatment.
- Findings explain why verification is needed and link to primary sources when
  available.
- Every analysis starts as `pending_clinician_review` and receives a
  cryptographically random one-time review token.
- Audit records store event metadata, not the question or clinician narrative.
- A production implementation would additionally require authentication,
  authorization, encryption, consent, provenance, terminology services,
  validation, monitoring, governance, and regulatory review.

## Evidence and interoperability references

The bundled evidence index was reviewed on August 16, 2026. It intentionally
stores short paraphrases and links rather than reproducing guidelines.

- [HL7 FHIR R4](https://hl7.org/fhir/R4/) for interoperable clinical resources.
- [CDS Hooks current specification](https://cds-hooks.org/specification/current/)
  and the mature [`patient-view` hook](https://cds-hooks.org/hooks/patient-view/).
- [DailyMed warfarin prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=36a919ce-7a21-40c0-9af5-2299bf2b1f97)
  for labeled bleeding-risk and interaction context.
- [CDC adult immunization schedule](https://www.cdc.gov/vaccines/hcp/imz-schedules/adult-age.html)
  as an example of a source clinicians must verify for currency and individual
  applicability.

## Testing

```bash
cd backend
uv run ruff check .
uv run pytest
cd ../frontend
npm run build
```

Tests cover agent coordination, medication/laboratory signals, urgent phrase
escalation, FHIR bundles, CDS Hooks, evidence links, review-token validation,
human return decisions, masked identifiers, and API error handling.

## License

MIT. See [LICENSE](LICENSE).

## Author

Built by [Ashok Chinthakindi](https://github.com/ashokchinthak6).
