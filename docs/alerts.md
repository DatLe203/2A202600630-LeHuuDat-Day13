# Alert Rules and Runbooks

## 1. High latency P95
- Severity: P2
- Trigger: `latency_p95_ms > 3000 for 30m`
- SLO Target: 99.5% requests < 3000ms
- Impact: tail latency breaches SLO
- First checks:
  1. Open top slow traces in the last 1h
  2. Compare RAG span vs LLM span
  3. Check if incident toggle `rag_slow` is enabled
- Mitigation:
  - truncate long queries
  - fallback retrieval source
  - lower prompt size

## 2. High error rate
- Severity: P1
- Trigger: `error_rate_pct > 2 for 5m`
- SLO Target: 99.0% successful requests
- Impact: users receive failed responses
- First checks:
  1. Group logs by `error_type`
  2. Inspect failed traces
  3. Determine whether failures are LLM, tool, or schema related
- Mitigation:
  - rollback latest change
  - disable failing tool
  - retry with fallback model

## 3. Cost budget spike
- Severity: P2
- Trigger: `hourly_cost_usd > 2x_baseline for 15m`
- SLO Target: daily_cost_usd < $2.50
- Impact: burn rate exceeds budget
- First checks:
  1. Split traces by feature and model
  2. Compare tokens_in/tokens_out
  3. Check if `cost_spike` incident was enabled
- Mitigation:
  - shorten prompts
  - route easy requests to cheaper model
  - apply prompt cache

## 4. Low quality score
- Severity: P3
- Trigger: `quality_score_avg < 0.75 for 15m`
- SLO Target: 95% of requests score > 0.75
- Impact: degraded answer quality, potential user churn
- First checks:
  1. Review recent queries in Langfuse traces
  2. Check RAG retrieval doc count (low doc_count may indicate retrieval failure)
  3. Look for `[REDACTED` tokens in response previews reducing score
- Mitigation:
  - improve retrieval with richer data/embeddings
  - tune prompt for better grounding
  - add quality re-rank step

## 5. SLO breach (P99 latency)
- Severity: P1
- Trigger: `latency_p99_ms > 5000 for 5m`
- SLO Target: 99.5% of requests < 3000ms P95
- Impact: severe tail latency breaches multi-window SLO budget
- First checks:
  1. Check for active incidents (`rag_slow`, `tool_fail`)
  2. Inspect P99 traces for outliers
  3. Verify infra health (memory, CPU)
- Mitigation:
  - enable fast-path fallback
  - shed non-critical load
  - page on-call engineer immediately
