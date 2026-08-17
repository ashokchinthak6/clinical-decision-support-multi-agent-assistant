"""Synthetic patient records and a small, evidence-linked knowledge base."""

from datetime import UTC, datetime, timedelta

from .models import Condition, EvidenceSource, Medication, Observation, Patient

NOW = datetime.now(UTC)

PATIENTS = [
    Patient(
        id="patient-001",
        name="Evelyn Carter",
        birth_date="1958-04-12",
        sex="female",
        mrn_masked="••••4821",
    ),
    Patient(
        id="patient-002",
        name="Daniel Lee",
        birth_date="1972-09-03",
        sex="male",
        mrn_masked="••••7314",
    ),
]

CONDITIONS = {
    "patient-001": [
        Condition(code="I48.91", display="Atrial fibrillation"),
        Condition(code="I10", display="Hypertension"),
    ],
    "patient-002": [
        Condition(code="E11.9", display="Type 2 diabetes mellitus"),
        Condition(code="I10", display="Hypertension"),
    ],
}

MEDICATIONS = {
    "patient-001": [
        Medication(code="855332", display="Warfarin", dose="5 mg daily"),
        Medication(code="5640", display="Ibuprofen", dose="400 mg as needed"),
        Medication(code="29046", display="Lisinopril", dose="20 mg daily"),
    ],
    "patient-002": [
        Medication(code="6809", display="Metformin", dose="1000 mg twice daily"),
        Medication(code="29046", display="Lisinopril", dose="10 mg daily"),
        Medication(code="8588", display="Potassium chloride", dose="20 mEq daily"),
    ],
}

OBSERVATIONS = {
    "patient-001": [
        Observation(
            code="6301-6",
            display="INR",
            value=4.2,
            unit="ratio",
            reference_range="2.0–3.0 (demo target)",
            observed_at=NOW - timedelta(hours=3),
        ),
        Observation(
            code="718-7",
            display="Hemoglobin",
            value=10.7,
            unit="g/dL",
            reference_range="12.0–16.0",
            observed_at=NOW - timedelta(hours=3),
        ),
        Observation(
            code="85354-9",
            display="Blood pressure systolic",
            value=148,
            unit="mmHg",
            reference_range="organization-defined",
            observed_at=NOW - timedelta(hours=1),
        ),
    ],
    "patient-002": [
        Observation(
            code="6298-4",
            display="Potassium",
            value=5.6,
            unit="mmol/L",
            reference_range="3.5–5.1",
            observed_at=NOW - timedelta(hours=4),
        ),
        Observation(
            code="4548-4",
            display="Hemoglobin A1c",
            value=8.4,
            unit="%",
            reference_range="individualized clinical target",
            observed_at=NOW - timedelta(days=2),
        ),
        Observation(
            code="98979-8",
            display="eGFR",
            value=44,
            unit="mL/min/1.73m2",
            reference_range=">=60",
            observed_at=NOW - timedelta(days=2),
        ),
    ],
}

EVIDENCE = [
    EvidenceSource(
        id="warfarin-label",
        title="Warfarin Sodium Prescribing Information",
        organization="DailyMed, U.S. National Library of Medicine",
        url=(
            "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?"
            "setid=36a919ce-7a21-40c0-9af5-2299bf2b1f97"
        ),
        reviewed_on="2026-08-16",
        summary=(
            "Warfarin carries major bleeding risk; INR and interacting drugs "
            "require monitoring. NSAIDs may add gastrointestinal bleeding risk."
        ),
        keywords=["warfarin", "ibuprofen", "nsaid", "inr", "bleeding"],
    ),
    EvidenceSource(
        id="fhir-r4",
        title="HL7 FHIR Release 4",
        organization="HL7 International",
        url="https://hl7.org/fhir/R4/",
        reviewed_on="2026-08-16",
        summary=(
            "FHIR defines interoperable resources for patients, observations, "
            "conditions, and medication information."
        ),
        keywords=["fhir", "patient", "observation", "medication", "condition"],
    ),
    EvidenceSource(
        id="cds-hooks",
        title="CDS Hooks Current Specification",
        organization="CDS Hooks / HL7",
        url="https://cds-hooks.org/specification/current/",
        reviewed_on="2026-08-16",
        summary=(
            "CDS Hooks supports workflow-triggered decision support that returns "
            "information and suggestions to a clinical system."
        ),
        keywords=["cds", "hooks", "patient-view", "ehr", "workflow"],
    ),
    EvidenceSource(
        id="cdc-immunization",
        title="Adult Immunization Schedule",
        organization="U.S. Centers for Disease Control and Prevention",
        url="https://www.cdc.gov/vaccines/hcp/imz-schedules/adult-age.html",
        reviewed_on="2026-08-16",
        summary=(
            "Clinicians should use the current CDC schedule and patient-specific "
            "indications, precautions, and shared decision-making."
        ),
        keywords=["vaccine", "vaccination", "immunization", "preventive"],
    ),
]
