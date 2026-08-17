"""Read-only access to synthetic FHIR-style clinical data."""

from .data import CONDITIONS, EVIDENCE, MEDICATIONS, OBSERVATIONS, PATIENTS
from .models import Condition, EvidenceSource, Medication, Observation, Patient


class ClinicalRepository:
    def patients(self) -> list[Patient]:
        return PATIENTS

    def patient(self, patient_id: str) -> Patient:
        patient = next((row for row in PATIENTS if row.id == patient_id), None)
        if patient is None:
            raise ValueError("Synthetic patient was not found")
        return patient

    def conditions(self, patient_id: str) -> list[Condition]:
        self.patient(patient_id)
        return CONDITIONS.get(patient_id, [])

    def medications(self, patient_id: str) -> list[Medication]:
        self.patient(patient_id)
        return MEDICATIONS.get(patient_id, [])

    def observations(self, patient_id: str) -> list[Observation]:
        self.patient(patient_id)
        return OBSERVATIONS.get(patient_id, [])

    def evidence(self) -> list[EvidenceSource]:
        return EVIDENCE

    def fhir_bundle(self, patient_id: str) -> dict:
        patient = self.patient(patient_id)
        entries = [
            {
                "resource": {
                    "resourceType": "Patient",
                    "id": patient.id,
                    "name": [{"text": patient.name}],
                    "birthDate": patient.birth_date,
                    "gender": patient.sex,
                    "identifier": [{"value": patient.mrn_masked}],
                }
            }
        ]
        entries.extend(
            {
                "resource": {
                    "resourceType": "Condition",
                    "clinicalStatus": {"text": row.status},
                    "code": {
                        "coding": [
                            {
                                "system": "http://hl7.org/fhir/sid/icd-10-cm",
                                "code": row.code,
                                "display": row.display,
                            }
                        ]
                    },
                    "subject": {"reference": f"Patient/{patient_id}"},
                }
            }
            for row in self.conditions(patient_id)
        )
        entries.extend(
            {
                "resource": {
                    "resourceType": "MedicationStatement",
                    "status": row.status,
                    "medicationCodeableConcept": {
                        "coding": [{"code": row.code, "display": row.display}]
                    },
                    "subject": {"reference": f"Patient/{patient_id}"},
                    "dosage": [{"text": row.dose}],
                }
            }
            for row in self.medications(patient_id)
        )
        entries.extend(
            {
                "resource": {
                    "resourceType": "Observation",
                    "status": "final",
                    "code": {"coding": [{"code": row.code, "display": row.display}]},
                    "subject": {"reference": f"Patient/{patient_id}"},
                    "valueQuantity": {"value": row.value, "unit": row.unit},
                    "effectiveDateTime": row.observed_at.isoformat(),
                }
            }
            for row in self.observations(patient_id)
        )
        return {"resourceType": "Bundle", "type": "collection", "entry": entries}
