"""Domain, interoperability, and API models."""

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class Severity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class ReviewStatus(StrEnum):
    PENDING = "pending_clinician_review"
    ACCEPTED = "accepted"
    RETURNED = "returned_for_revision"


class ReviewDecision(StrEnum):
    ACCEPT = "accept"
    RETURN = "return"


class Patient(BaseModel):
    id: str
    name: str
    birth_date: str
    sex: str
    mrn_masked: str


class Condition(BaseModel):
    code: str
    display: str
    status: str = "active"


class Medication(BaseModel):
    code: str
    display: str
    dose: str
    status: str = "active"


class Observation(BaseModel):
    code: str
    display: str
    value: float
    unit: str
    reference_range: str
    observed_at: datetime


class EvidenceSource(BaseModel):
    id: str
    title: str
    organization: str
    url: str
    reviewed_on: str
    summary: str
    keywords: list[str]


class Finding(BaseModel):
    agent: str
    title: str
    detail: str
    severity: Severity
    evidence_ids: list[str] = Field(default_factory=list)


class SuggestedAction(BaseModel):
    label: str
    rationale: str
    owner: str = "clinician"


class ClinicalCase(BaseModel):
    id: str
    patient_id: str
    status: ReviewStatus
    summary: str
    findings: list[Finding]
    suggested_actions: list[SuggestedAction]
    evidence: list[EvidenceSource]
    review_token: str | None = None
    created_at: datetime
    reviewed_at: datetime | None = None
    clinician_note: str | None = None


class AnalyzeRequest(BaseModel):
    patient_id: str
    question: str = Field(min_length=3, max_length=1000)


class ReviewRequest(BaseModel):
    decision: ReviewDecision
    review_token: str
    clinician_note: str = Field(min_length=2, max_length=1000)


class AuditEvent(BaseModel):
    id: str
    event_type: str
    actor: str
    resource_id: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)
    occurred_at: datetime
