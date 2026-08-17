"""Application dependency assembly."""

from .agents import SupervisorAgent
from .audit import AuditLog
from .repository import ClinicalRepository
from .services import ClinicalDecisionService


class ApplicationContainer:
    def __init__(self) -> None:
        self.repository = ClinicalRepository()
        self.audit_log = AuditLog()
        self.supervisor = SupervisorAgent(self.repository)
        self.decision_service = ClinicalDecisionService(
            self.repository,
            self.supervisor,
            self.audit_log,
        )


container = ApplicationContainer()
