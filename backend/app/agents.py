"""Deterministic specialist agents for a clinician-facing demo."""

import re

from .models import Finding, Severity, SuggestedAction
from .repository import ClinicalRepository


class ClinicalSummaryAgent:
    name = "clinical_summary_agent"

    def __init__(self, repository: ClinicalRepository) -> None:
        self.repository = repository

    def run(self, patient_id: str) -> tuple[str, list[Finding]]:
        patient = self.repository.patient(patient_id)
        conditions = self.repository.conditions(patient_id)
        medications = self.repository.medications(patient_id)
        observations = self.repository.observations(patient_id)
        summary = (
            f"{patient.name} has {len(conditions)} active demo conditions, "
            f"{len(medications)} recorded medications, and "
            f"{len(observations)} recent observations."
        )
        return summary, [
            Finding(
                agent=self.name,
                title="Synthetic chart assembled",
                detail=(
                    "FHIR-style conditions, medication statements, and "
                    "observations were normalized for specialist review."
                ),
                severity=Severity.INFO,
                evidence_ids=["fhir-r4"],
            )
        ]


class MedicationSafetyAgent:
    name = "medication_safety_agent"

    def __init__(self, repository: ClinicalRepository) -> None:
        self.repository = repository

    def run(self, patient_id: str) -> list[Finding]:
        names = {
            medication.display.casefold()
            for medication in self.repository.medications(patient_id)
        }
        observations = {
            item.display.casefold(): item.value
            for item in self.repository.observations(patient_id)
        }
        findings: list[Finding] = []

        if "warfarin" in names and "ibuprofen" in names:
            findings.append(
                Finding(
                    agent=self.name,
                    title="Anticoagulant and NSAID review",
                    detail=(
                        "Warfarin and ibuprofen are recorded together. The "
                        "prescribing information identifies additional bleeding "
                        "risk with NSAIDs; verify intent and alternatives."
                    ),
                    severity=Severity.CRITICAL,
                    evidence_ids=["warfarin-label"],
                )
            )

        if "lisinopril" in names and "potassium chloride" in names:
            potassium = observations.get("potassium")
            detail = (
                "Lisinopril and potassium supplementation are recorded together; "
                "review the current potassium result and clinical intent."
            )
            findings.append(
                Finding(
                    agent=self.name,
                    title="Medication–laboratory review",
                    detail=detail,
                    severity=(
                        Severity.CRITICAL
                        if potassium is not None and potassium > 5.1
                        else Severity.WARNING
                    ),
                )
            )
        return findings


class RiskEscalationAgent:
    name = "risk_escalation_agent"

    def __init__(self, repository: ClinicalRepository) -> None:
        self.repository = repository

    def run(self, patient_id: str, question: str) -> list[Finding]:
        observations = {
            item.display.casefold(): item
            for item in self.repository.observations(patient_id)
        }
        findings: list[Finding] = []
        inr = observations.get("inr")
        if inr and inr.value > 4:
            findings.append(
                Finding(
                    agent=self.name,
                    title="High-priority anticoagulation review",
                    detail=(
                        f"The synthetic INR is {inr.value:g}. The warfarin label "
                        "lists INR above 4 as a bleeding risk factor. Route this "
                        "case to the responsible clinician without autonomous action."
                    ),
                    severity=Severity.CRITICAL,
                    evidence_ids=["warfarin-label"],
                )
            )

        potassium = observations.get("potassium")
        if potassium and potassium.value > 5.1:
            findings.append(
                Finding(
                    agent=self.name,
                    title="Out-of-range laboratory result",
                    detail=(
                        f"The synthetic potassium result is {potassium.value:g} "
                        f"{potassium.unit}, outside the supplied reference range. "
                        "Confirm the result and review using local clinical policy."
                    ),
                    severity=Severity.CRITICAL,
                )
            )

        red_flags = {
            "chest pain",
            "shortness of breath",
            "one-sided weakness",
            "severe bleeding",
            "loss of consciousness",
        }
        matched = sorted(flag for flag in red_flags if flag in question.casefold())
        if matched:
            findings.append(
                Finding(
                    agent=self.name,
                    title="Urgent symptom phrase detected",
                    detail=(
                        f"Detected: {', '.join(matched)}. Activate the organization's "
                        "urgent clinical assessment pathway; this demo does not triage."
                    ),
                    severity=Severity.CRITICAL,
                )
            )
        return findings


class GuidelineRetrievalAgent:
    name = "guideline_retrieval_agent"

    def __init__(self, repository: ClinicalRepository) -> None:
        self.repository = repository

    def run(self, patient_id: str, question: str) -> tuple[list[Finding], list[str]]:
        medications = " ".join(
            item.display for item in self.repository.medications(patient_id)
        )
        conditions = " ".join(
            item.display for item in self.repository.conditions(patient_id)
        )
        search_text = f"{question} {medications} {conditions}".lower()
        tokens = set(re.findall(r"[a-z0-9]+", search_text))
        ranked = sorted(
            self.repository.evidence(),
            key=lambda source: len(tokens.intersection(source.keywords)),
            reverse=True,
        )
        selected = [
            source
            for source in ranked
            if tokens.intersection(source.keywords)
        ][:3]
        if not selected:
            selected = [
                source
                for source in ranked
                if source.id in {"fhir-r4", "cds-hooks"}
            ]
        return (
            [
                Finding(
                    agent=self.name,
                    title="Evidence retrieved for clinician review",
                    detail=(
                        f"Matched {len(selected)} curated source(s). Source dates "
                        "and links are shown so the clinician can verify currency."
                    ),
                    severity=Severity.INFO,
                    evidence_ids=[source.id for source in selected],
                )
            ],
            [source.id for source in selected],
        )


class CarePlanDraftAgent:
    name = "care_plan_draft_agent"

    def run(self, findings: list[Finding]) -> list[SuggestedAction]:
        actions = [
            SuggestedAction(
                label="Verify source data",
                rationale=(
                    "Confirm medication reconciliation, observation timing, units, "
                    "reference ranges, and patient context in the source record."
                ),
            ),
            SuggestedAction(
                label="Review linked evidence",
                rationale=(
                    "Open the cited primary sources and apply current organizational "
                    "policy before making any clinical decision."
                ),
            ),
        ]
        if any(item.severity == Severity.CRITICAL for item in findings):
            actions.insert(
                0,
                SuggestedAction(
                    label="Escalate for timely clinician assessment",
                    rationale=(
                        "One or more high-priority findings require human assessment; "
                        "the system must not execute treatment or ordering actions."
                    ),
                ),
            )
        return actions


class SupervisorAgent:
    name = "supervisor_agent"

    def __init__(self, repository: ClinicalRepository) -> None:
        self.summary_agent = ClinicalSummaryAgent(repository)
        self.medication_agent = MedicationSafetyAgent(repository)
        self.risk_agent = RiskEscalationAgent(repository)
        self.guideline_agent = GuidelineRetrievalAgent(repository)
        self.plan_agent = CarePlanDraftAgent()

    def run(
        self, patient_id: str, question: str
    ) -> tuple[str, list[Finding], list[SuggestedAction], list[str]]:
        summary, findings = self.summary_agent.run(patient_id)
        findings.extend(self.medication_agent.run(patient_id))
        findings.extend(self.risk_agent.run(patient_id, question))
        evidence_findings, evidence_ids = self.guideline_agent.run(
            patient_id, question
        )
        findings.extend(evidence_findings)
        evidence_ids.extend(
            evidence_id
            for finding in findings
            for evidence_id in finding.evidence_ids
        )
        unique_evidence = list(dict.fromkeys(evidence_ids))
        return summary, findings, self.plan_agent.run(findings), unique_evidence
