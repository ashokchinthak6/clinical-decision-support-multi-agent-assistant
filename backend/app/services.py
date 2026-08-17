"""Case creation and clinician review workflow."""

import secrets
from datetime import UTC, datetime
from uuid import uuid4

from .agents import SupervisorAgent
from .audit import AuditLog
from .models import ClinicalCase, ReviewDecision, ReviewStatus
from .repository import ClinicalRepository


class ClinicalDecisionService:
    def __init__(
        self,
        repository: ClinicalRepository,
        supervisor: SupervisorAgent,
        audit_log: AuditLog,
    ) -> None:
        self.repository = repository
        self.supervisor = supervisor
        self.audit_log = audit_log
        self._cases: dict[str, ClinicalCase] = {}

    def analyze(self, patient_id: str, question: str) -> ClinicalCase:
        self.repository.patient(patient_id)
        summary, findings, actions, evidence_ids = self.supervisor.run(
            patient_id, question
        )
        evidence = [
            item for item in self.repository.evidence() if item.id in evidence_ids
        ]
        case = ClinicalCase(
            id=f"case-{uuid4().hex[:12]}",
            patient_id=patient_id,
            status=ReviewStatus.PENDING,
            summary=summary,
            findings=findings,
            suggested_actions=actions,
            evidence=evidence,
            review_token=secrets.token_urlsafe(16),
            created_at=datetime.now(UTC),
        )
        self._cases[case.id] = case
        self.audit_log.record(
            "clinical_case_created",
            "demo-clinician",
            case.id,
            {"patient_id": patient_id, "finding_count": len(findings)},
        )
        return case

    def get_case(self, case_id: str) -> ClinicalCase:
        case = self._cases.get(case_id)
        if case is None:
            raise ValueError("Clinical decision support case was not found")
        return case

    def list_cases(self) -> list[ClinicalCase]:
        return list(reversed(list(self._cases.values())))

    def review(
        self,
        case_id: str,
        decision: ReviewDecision,
        token: str,
        clinician_note: str,
    ) -> ClinicalCase:
        case = self.get_case(case_id)
        if case.status != ReviewStatus.PENDING:
            raise ValueError("This case has already been reviewed")
        if not case.review_token or not secrets.compare_digest(
            case.review_token,
            token,
        ):
            self.audit_log.record(
                "clinical_review_failed",
                "demo-clinician",
                case.id,
                {"reason": "invalid_token"},
            )
            raise ValueError("Review token is invalid")

        case.status = (
            ReviewStatus.ACCEPTED
            if decision == ReviewDecision.ACCEPT
            else ReviewStatus.RETURNED
        )
        case.review_token = None
        case.reviewed_at = datetime.now(UTC)
        case.clinician_note = clinician_note.strip()
        self.audit_log.record(
            "clinical_case_reviewed",
            "demo-clinician",
            case.id,
            {"decision": decision.value},
        )
        return case
