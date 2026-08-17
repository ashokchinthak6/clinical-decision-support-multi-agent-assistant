"""FHIR-style repository tests."""

import pytest

from app.repository import ClinicalRepository


def test_fhir_bundle_contains_expected_resources() -> None:
    bundle = ClinicalRepository().fhir_bundle("patient-001")

    resource_types = {
        entry["resource"]["resourceType"] for entry in bundle["entry"]
    }
    assert bundle["resourceType"] == "Bundle"
    assert {
        "Patient",
        "Condition",
        "MedicationStatement",
        "Observation",
    }.issubset(resource_types)


def test_unknown_patient_is_rejected() -> None:
    with pytest.raises(ValueError, match="not found"):
        ClinicalRepository().patient("patient-unknown")


def test_patient_identifier_is_masked() -> None:
    patient = ClinicalRepository().patient("patient-001")

    assert patient.mrn_masked.startswith("••••")
    assert len(patient.mrn_masked) == 8
