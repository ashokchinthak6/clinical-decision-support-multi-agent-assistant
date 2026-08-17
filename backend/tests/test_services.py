"""Clinician review control tests."""

import pytest

from app.agents import SupervisorAgent
from app.audit import AuditLog
from app.models import ReviewDecision, ReviewStatus
from app.repository import ClinicalRepository
from app.services import ClinicalDecisionService


@pytest.fixture
def service() -> ClinicalDecisionService:
    repository = ClinicalRepository()
    return ClinicalDecisionService(
        repository,
        SupervisorAgent(repository),
        AuditLog(),
    )


def test_analysis_requires_clinician_review(service: ClinicalDecisionService) -> None:
    case = service.analyze("patient-001", "Review this chart")

    assert case.status == ReviewStatus.PENDING
    assert case.review_token
    assert case.findings
    assert all(action.owner == "clinician" for action in case.suggested_actions)


def test_invalid_review_token_is_rejected(service: ClinicalDecisionService) -> None:
    case = service.analyze("patient-001", "Review this chart")

    with pytest.raises(ValueError, match="invalid"):
        service.review(
            case.id,
            ReviewDecision.ACCEPT,
            "incorrect",
            "Reviewed by clinician",
        )


def test_clinician_can_return_case(service: ClinicalDecisionService) -> None:
    case = service.analyze("patient-002", "Review potassium")

    reviewed = service.review(
        case.id,
        ReviewDecision.RETURN,
        str(case.review_token),
        "Verify medication reconciliation",
    )

    assert reviewed.status == ReviewStatus.RETURNED
    assert reviewed.review_token is None
    assert reviewed.reviewed_at is not None
