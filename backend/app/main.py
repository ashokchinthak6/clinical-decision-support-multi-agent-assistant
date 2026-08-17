"""FastAPI gateway with REST, FHIR-style, and CDS Hooks interfaces."""

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .models import AnalyzeRequest, ClinicalCase, ReviewRequest
from .orchestrator import container

settings = get_settings()
app = FastAPI(
    title="Clinical Decision Support Multi-Agent Assistant",
    version="1.0.0",
    description=(
        "Synthetic clinician-review demonstration with FHIR-style data, "
        "CDS Hooks, evidence links, agent findings, and human approval."
    ),
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "mode": "synthetic-clinician-demo",
        "autonomous_clinical_actions": False,
    }


@app.get("/api/patients")
def patients() -> list[dict]:
    return [item.model_dump(mode="json") for item in container.repository.patients()]


@app.get("/api/patients/{patient_id}")
def patient_chart(patient_id: str) -> dict:
    try:
        return {
            "patient": container.repository.patient(patient_id).model_dump(
                mode="json"
            ),
            "conditions": [
                item.model_dump(mode="json")
                for item in container.repository.conditions(patient_id)
            ],
            "medications": [
                item.model_dump(mode="json")
                for item in container.repository.medications(patient_id)
            ],
            "observations": [
                item.model_dump(mode="json")
                for item in container.repository.observations(patient_id)
            ],
        }
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.get("/fhir/Patient/{patient_id}/$everything")
def patient_everything(patient_id: str) -> dict:
    try:
        return container.repository.fhir_bundle(patient_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.post("/api/analyze", response_model=ClinicalCase)
def analyze(request: AnalyzeRequest) -> ClinicalCase:
    try:
        return container.decision_service.analyze(
            request.patient_id,
            request.question,
        )
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@app.get("/api/cases", response_model=list[ClinicalCase])
def cases() -> list[ClinicalCase]:
    return container.decision_service.list_cases()


@app.post("/api/cases/{case_id}/review", response_model=ClinicalCase)
def review_case(case_id: str, request: ReviewRequest) -> ClinicalCase:
    try:
        return container.decision_service.review(
            case_id,
            request.decision,
            request.review_token,
            request.clinician_note,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.get("/api/evidence")
def evidence() -> list[dict]:
    return [
        item.model_dump(mode="json") for item in container.repository.evidence()
    ]


@app.get("/api/audit")
def audit() -> list[dict]:
    return [
        item.model_dump(mode="json")
        for item in container.audit_log.list_events()
    ]


@app.get("/cds-services")
def cds_discovery() -> dict:
    return {
        "services": [
            {
                "hook": "patient-view",
                "title": "Multi-agent clinical chart review",
                "description": (
                    "Returns evidence-linked cards from synthetic patient data"
                ),
                "id": "clinical-chart-review",
                "prefetch": {
                    "patient": "Patient/{{context.patientId}}",
                    "observations": "Observation?patient={{context.patientId}}",
                },
            }
        ]
    }


@app.post("/cds-services/clinical-chart-review")
def cds_patient_view(payload: dict[str, Any]) -> dict:
    context = payload.get("context", {})
    patient_id = context.get("patientId")
    if not patient_id:
        raise HTTPException(status_code=400, detail="context.patientId is required")
    try:
        case = container.decision_service.analyze(
            patient_id,
            "CDS Hooks patient-view chart safety review",
        )
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    cards = []
    for finding in case.findings:
        source = next(
            (
                item
                for item in case.evidence
                if item.id in finding.evidence_ids
            ),
            None,
        )
        card = {
            "summary": finding.title,
            "detail": finding.detail,
            "indicator": finding.severity.value,
            "source": {"label": finding.agent},
        }
        if source:
            card["links"] = [
                {"label": source.title, "url": source.url, "type": "absolute"}
            ]
        cards.append(card)
    return {"cards": cards}
