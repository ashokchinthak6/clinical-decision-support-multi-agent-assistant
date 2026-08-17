"""Specialist and supervisor behavior tests."""

from app.agents import SupervisorAgent
from app.models import Severity
from app.repository import ClinicalRepository


def test_warfarin_case_flags_interaction_and_inr() -> None:
    supervisor = SupervisorAgent(ClinicalRepository())

    _, findings, actions, evidence_ids = supervisor.run(
        "patient-001",
        "Review anticoagulation safety",
    )

    titles = {item.title for item in findings}
    assert "Anticoagulant and NSAID review" in titles
    assert "High-priority anticoagulation review" in titles
    assert "warfarin-label" in evidence_ids
    assert actions[0].label == "Escalate for timely clinician assessment"


def test_medication_lab_signal_is_critical() -> None:
    supervisor = SupervisorAgent(ClinicalRepository())

    _, findings, _, _ = supervisor.run(
        "patient-002",
        "Review medications and recent labs",
    )

    medication_finding = next(
        item for item in findings if item.title == "Medication–laboratory review"
    )
    assert medication_finding.severity == Severity.CRITICAL


def test_red_flag_phrase_routes_to_human_pathway() -> None:
    supervisor = SupervisorAgent(ClinicalRepository())

    _, findings, _, _ = supervisor.run(
        "patient-002",
        "The patient reports chest pain and shortness of breath",
    )

    finding = next(
        item for item in findings if item.title == "Urgent symptom phrase detected"
    )
    assert finding.severity == Severity.CRITICAL
    assert "does not triage" in finding.detail
