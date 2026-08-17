import { useEffect, useMemo, useState } from "react";
import type { FormEvent } from "react";

type Patient = {
  id: string;
  name: string;
  birth_date: string;
  sex: string;
  mrn_masked: string;
};

type Chart = {
  patient: Patient;
  conditions: Array<{ code: string; display: string }>;
  medications: Array<{ code: string; display: string; dose: string }>;
  observations: Array<{
    code: string;
    display: string;
    value: number;
    unit: string;
    reference_range: string;
  }>;
};

type Finding = {
  agent: string;
  title: string;
  detail: string;
  severity: "info" | "warning" | "critical";
  evidence_ids: string[];
};

type ClinicalCase = {
  id: string;
  patient_id: string;
  status: string;
  summary: string;
  findings: Finding[];
  suggested_actions: Array<{ label: string; rationale: string; owner: string }>;
  evidence: Array<{
    id: string;
    title: string;
    organization: string;
    url: string;
    reviewed_on: string;
    summary: string;
  }>;
  review_token?: string | null;
};

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

const agentNames: Record<string, string> = {
  clinical_summary_agent: "Clinical Summary",
  medication_safety_agent: "Medication Safety",
  risk_escalation_agent: "Risk & Escalation",
  guideline_retrieval_agent: "Evidence Retrieval",
  care_plan_draft_agent: "Care Plan Draft",
};

export default function App() {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [selectedId, setSelectedId] = useState("patient-001");
  const [chart, setChart] = useState<Chart | null>(null);
  const [question, setQuestion] = useState(
    "Review medications, recent observations, and safety priorities.",
  );
  const [clinicalCase, setClinicalCase] = useState<ClinicalCase | null>(null);
  const [note, setNote] = useState("Reviewed against the synthetic chart.");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`${API_BASE}/api/patients`)
      .then((response) => response.json())
      .then(setPatients)
      .catch(() => setError("Unable to load the synthetic patient list."));
  }, []);

  useEffect(() => {
    setClinicalCase(null);
    fetch(`${API_BASE}/api/patients/${selectedId}`)
      .then((response) => response.json())
      .then(setChart)
      .catch(() => setError("Unable to load the synthetic chart."));
  }, [selectedId]);

  const criticalCount = useMemo(
    () =>
      clinicalCase?.findings.filter((item) => item.severity === "critical").length ??
      0,
    [clinicalCase],
  );

  async function analyze(event: FormEvent) {
    event.preventDefault();
    if (!question.trim()) return;
    setLoading(true);
    setError("");
    try {
      const response = await fetch(`${API_BASE}/api/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ patient_id: selectedId, question }),
      });
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail ?? "Analysis failed");
      setClinicalCase(body);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Analysis failed");
    } finally {
      setLoading(false);
    }
  }

  async function review(decision: "accept" | "return") {
    if (!clinicalCase?.review_token || note.trim().length < 2) return;
    setLoading(true);
    try {
      const response = await fetch(
        `${API_BASE}/api/cases/${clinicalCase.id}/review`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            decision,
            review_token: clinicalCase.review_token,
            clinician_note: note,
          }),
        },
      );
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail ?? "Review failed");
      setClinicalCase(body);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Review failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <aside className="patient-rail">
        <div className="brand-mark">CDS</div>
        <div>
          <span className="eyebrow">Agentic clinical workflow</span>
          <h1>Clinical Decision Support</h1>
          <p className="subtle">
            Evidence-linked, synthetic, and always clinician reviewed.
          </p>
        </div>

        <section>
          <h2>Demo patients</h2>
          <div className="patient-list">
            {patients.map((patient) => (
              <button
                className={patient.id === selectedId ? "active" : ""}
                key={patient.id}
                onClick={() => setSelectedId(patient.id)}
              >
                <span>{patient.name}</span>
                <small>{patient.mrn_masked}</small>
              </button>
            ))}
          </div>
        </section>

        <div className="safety-note">
          <strong>Portfolio demonstration</strong>
          <span>No diagnosis, prescribing, treatment, or real patient data.</span>
        </div>
      </aside>

      <section className="workspace">
        <header className="topbar">
          <div>
            <span className="eyebrow">Clinician workspace</span>
            <h2>{chart?.patient.name ?? "Loading chart…"}</h2>
            <p>
              DOB {chart?.patient.birth_date} · {chart?.patient.sex} · MRN {" "}
              {chart?.patient.mrn_masked}
            </p>
          </div>
          <div className="mode-chip"><span /> Synthetic mode</div>
        </header>

        <div className="clinical-grid">
          <section className="chart-panel">
            <div className="section-heading">
              <div>
                <span className="eyebrow">FHIR-style chart</span>
                <h3>Current clinical context</h3>
              </div>
            </div>

            <div className="chart-section">
              <h4>Conditions</h4>
              <div className="tag-row">
                {chart?.conditions.map((item) => (
                  <span className="tag" key={item.code}>{item.display}</span>
                ))}
              </div>
            </div>

            <div className="chart-section">
              <h4>Medications</h4>
              {chart?.medications.map((item) => (
                <div className="data-row" key={item.code}>
                  <strong>{item.display}</strong><span>{item.dose}</span>
                </div>
              ))}
            </div>

            <div className="chart-section">
              <h4>Recent observations</h4>
              <div className="observation-grid">
                {chart?.observations.map((item) => (
                  <div className="observation" key={item.code}>
                    <span>{item.display}</span>
                    <strong>{item.value} <small>{item.unit}</small></strong>
                    <em>Ref: {item.reference_range}</em>
                  </div>
                ))}
              </div>
            </div>
          </section>

          <section className="analysis-panel">
            <div className="section-heading">
              <div>
                <span className="eyebrow">Multi-agent analysis</span>
                <h3>Clinical review draft</h3>
              </div>
              {clinicalCase ? (
                <span className={`status ${clinicalCase.status}`}>
                  {clinicalCase.status.replaceAll("_", " ")}
                </span>
              ) : null}
            </div>

            <form className="analysis-form" onSubmit={analyze}>
              <textarea
                aria-label="Clinical review question"
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                rows={3}
              />
              <button disabled={loading || !question.trim()}>
                {loading ? "Running agents…" : "Run clinical review"}
              </button>
            </form>

            {error ? <p className="error">{error}</p> : null}

            {!clinicalCase ? (
              <div className="empty-state">
                <div className="agent-orbit">5</div>
                <h4>Five specialist agents are ready</h4>
                <p>
                  The supervisor will assemble the chart, check safety signals,
                  retrieve evidence, and draft actions for clinician review.
                </p>
              </div>
            ) : (
              <div className="results">
                <div className="result-summary">
                  <strong>{clinicalCase.summary}</strong>
                  <span>{criticalCount} high-priority finding(s)</span>
                </div>

                <div className="finding-list">
                  {clinicalCase.findings.map((finding, index) => (
                    <article className={`finding ${finding.severity}`} key={`${finding.title}-${index}`}>
                      <div className="finding-meta">
                        <span>{agentNames[finding.agent] ?? finding.agent}</span>
                        <em>{finding.severity}</em>
                      </div>
                      <h4>{finding.title}</h4>
                      <p>{finding.detail}</p>
                    </article>
                  ))}
                </div>

                <section className="actions-card">
                  <h4>Suggested actions for clinician review</h4>
                  {clinicalCase.suggested_actions.map((action) => (
                    <div key={action.label}>
                      <strong>{action.label}</strong>
                      <p>{action.rationale}</p>
                    </div>
                  ))}
                </section>

                <section className="evidence-card">
                  <h4>Evidence and interoperability references</h4>
                  {clinicalCase.evidence.map((source) => (
                    <a href={source.url} target="_blank" rel="noreferrer" key={source.id}>
                      <span>{source.organization}</span>
                      <strong>{source.title} ↗</strong>
                      <small>Reviewed {source.reviewed_on}</small>
                    </a>
                  ))}
                </section>
              </div>
            )}
          </section>
        </div>

        {clinicalCase?.status === "pending_clinician_review" ? (
          <div className="review-bar">
            <div>
              <strong>Clinician attestation required</strong>
              <span>No suggestion is applied automatically.</span>
            </div>
            <input
              aria-label="Clinician review note"
              value={note}
              onChange={(event) => setNote(event.target.value)}
            />
            <button className="return" onClick={() => review("return")}>Return</button>
            <button className="accept" onClick={() => review("accept")}>Accept draft</button>
          </div>
        ) : null}
      </section>
    </main>
  );
}
