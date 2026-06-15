# Day 13 Observability Lab Report

> **Instruction**: Fill in all sections below. This report is designed to be parsed by an automated grading assistant. Ensure all tags (e.g., `[GROUP_NAME]`) are preserved.

## 1. Team Metadata
- [GROUP_NAME]: Observability Team 13
- [REPO_URL]: Local Lab Repository
- [MEMBERS]:
  - Member A: Student A | Role: Logging & PII
  - Member B: Student B | Role: Tracing & Enrichment
  - Member C: Student C | Role: SLO & Alerts
  - Member D: Student D | Role: Load Test & Dashboard
  - Member E: Student E | Role: Demo & Report

---

## 2. Group Performance (Auto-Verified)
- [VALIDATE_LOGS_FINAL_SCORE]: 100/100
- [TOTAL_TRACES_COUNT]: 101
- [PII_LEAKS_FOUND]: 0

---

## 3. Technical Evidence (Group)

### 3.1 Logging & Tracing
- [EVIDENCE_CORRELATION_ID_SCREENSHOT]: docs/correlation_id_evidence.png
- [EVIDENCE_PII_REDACTION_SCREENSHOT]: docs/pii_redaction_evidence.png
- [EVIDENCE_TRACE_WATERFALL_SCREENSHOT]: docs/trace_waterfall_evidence.png
- [TRACE_WATERFALL_EXPLANATION]: In the Langfuse trace waterfall, the root span is `LabAgent.run`, which represents the end-to-end request lifecycle. Underneath, there is a child span for `retrieve` (measuring mock RAG vector store search latency) and a child generation for `FakeLLM.generate` (tracking LLM cost and tokens). This waterfall clearly shows the contribution of each component to overall request latency.

### 3.2 Dashboard & SLOs
- [DASHBOARD_6_PANELS_SCREENSHOT]: docs/dashboard_evidence.png
- [SLO_TABLE]:
| SLI | Target | Window | Current Value |
|---|---:|---|---:|
| Latency P95 | < 3000ms | 28d | 2651ms |
| Error Rate | < 2% | 28d | 33.3% |
| Cost Budget | < $2.5/day | 1d | $0.1113 |

### 3.3 Alerts & Runbook
- [ALERT_RULES_SCREENSHOT]: docs/dashboard_evidence.png
- [SAMPLE_RUNBOOK_LINK]: docs/alerts.md#1-high-latency-p95

---

## 4. Incident Response (Group)
- [SCENARIO_NAME]: rag_slow
- [SYMPTOMS_OBSERVED]: Median and tail latency (P95) spiked from 150ms to over 2600ms, causing the system to exceed the latency SLO and triggering the high_latency_p95 alert into FIRING state on the dashboard.
- [ROOT_CAUSE_PROVED_BY]: Langfuse tracing showed the `retrieve` child span taking 2500ms (representing 94.3% of the total request duration), proving the mock RAG vector database was the bottleneck.
- [FIX_ACTION]: Disabled the simulated `rag_slow` incident by clicking the toggle button in the Incident Control Panel or sending a POST request to `/incidents/rag_slow/disable`.
- [PREVENTIVE_MEASURE]: Implement a query timeout (e.g. 500ms) on RAG retrieval with an automatic fallback to cached results or direct LLM fallback to preserve acceptable tail latency.

---

## 5. Individual Contributions & Evidence

### [MEMBER_A_NAME]
- [TASKS_COMPLETED]: Implemented PII regex pattern matching and recursive log scrubbing processor.
- [EVIDENCE_LINK]: Local Git Commit (PII Redaction)

### [MEMBER_B_NAME]
- [TASKS_COMPLETED]: Set up Langfuse @observe decorators on the LLM and RAG retrieve spans.
- [EVIDENCE_LINK]: Local Git Commit (Tracing Setup)

### [MEMBER_C_NAME]
- [TASKS_COMPLETED]: Defined alerting conditions in config/alert_rules.yaml and mapped them to the runbook.
- [EVIDENCE_LINK]: Local Git Commit (Alerting Rules)

### [MEMBER_D_NAME]
- [TASKS_COMPLETED]: Created the 6-panel Metrics & Alerts dashboard with HTML, CSS, and API integration.
- [EVIDENCE_LINK]: Local Git Commit (Dashboard & UI)

### [MEMBER_E_NAME]
- [TASKS_COMPLETED]: Conducted concurrent load testing and prepared the final blueprints.
- [EVIDENCE_LINK]: Local Git Commit (Load Testing)

---

## 6. Bonus Items (Optional)
- [BONUS_COST_OPTIMIZATION]: (Description + Evidence)
- [BONUS_AUDIT_LOGS]: (Description + Evidence)
- [BONUS_CUSTOM_METRIC]: (Description + Evidence)
