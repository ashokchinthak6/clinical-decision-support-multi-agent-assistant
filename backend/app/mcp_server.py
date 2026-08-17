"""Read-oriented clinical tools exposed through FastMCP."""

from fastmcp import FastMCP

from .orchestrator import container

mcp = FastMCP("Clinical Decision Support MCP Server")


@mcp.tool(name="get_synthetic_patient_chart")
def get_synthetic_patient_chart(patient_id: str) -> dict:
    """Return a synthetic FHIR-style patient chart for clinician review."""

    container.audit_log.record("mcp_chart_read", "demo-clinician", patient_id)
    return container.repository.fhir_bundle(patient_id)


@mcp.tool(name="search_curated_clinical_evidence")
def search_curated_clinical_evidence(query: str) -> list[dict]:
    """Search the small curated source list using deterministic keyword matching."""

    tokens = set(query.casefold().split())
    matches = [
        source
        for source in container.repository.evidence()
        if tokens.intersection(source.keywords)
    ]
    return [item.model_dump(mode="json") for item in matches]


@mcp.tool(name="create_clinician_review_draft")
def create_clinician_review_draft(patient_id: str, question: str) -> dict:
    """Create an analysis draft; this tool never takes a clinical action."""

    case = container.decision_service.analyze(patient_id, question)
    return case.model_dump(mode="json", exclude={"review_token"})


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8001)
