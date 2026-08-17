"""API and CDS Hooks integration tests."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_is_explicitly_non_autonomous() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["autonomous_clinical_actions"] is False


def test_analyze_returns_evidence_linked_case() -> None:
    response = client.post(
        "/api/analyze",
        json={
            "patient_id": "patient-001",
            "question": "Review warfarin and INR safety",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "pending_clinician_review"
    assert body["evidence"]
    assert body["review_token"]


def test_cds_hooks_discovery_and_patient_view() -> None:
    discovery = client.get("/cds-services")
    invocation = client.post(
        "/cds-services/clinical-chart-review",
        json={
            "hook": "patient-view",
            "hookInstance": "demo-hook-001",
            "context": {"patientId": "patient-001"},
        },
    )

    assert discovery.status_code == 200
    assert discovery.json()["services"][0]["hook"] == "patient-view"
    assert invocation.status_code == 200
    assert invocation.json()["cards"]


def test_unknown_patient_returns_not_found() -> None:
    response = client.get("/api/patients/patient-unknown")

    assert response.status_code == 404
