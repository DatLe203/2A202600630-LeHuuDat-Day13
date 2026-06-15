from __future__ import annotations

import json
import os
from pathlib import Path
import yaml

from dotenv import load_dotenv

load_dotenv()

# Map LANGFUSE_BASE_URL to LANGFUSE_HOST if set
if "LANGFUSE_BASE_URL" in os.environ and "LANGFUSE_HOST" not in os.environ:
    os.environ["LANGFUSE_HOST"] = os.environ["LANGFUSE_BASE_URL"]

# Strip any surrounding quotes from credentials
for key in ["LANGFUSE_SECRET_KEY", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_HOST"]:
    if key in os.environ:
        os.environ[key] = os.environ[key].strip('"').strip("'")

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from structlog.contextvars import bind_contextvars

from .agent import LabAgent
from .incidents import disable, enable, status
from .logging_config import configure_logging, get_logger
from .metrics import record_error, snapshot
from .middleware import CorrelationIdMiddleware
from .pii import hash_user_id, summarize_text
from .schemas import ChatRequest, ChatResponse
from .tracing import tracing_enabled

configure_logging()
log = get_logger()
app = FastAPI(title="Day 13 Observability Lab")
app.add_middleware(CorrelationIdMiddleware)
agent = LabAgent()


@app.on_event("startup")
async def startup() -> None:
    log.info(
        "app_started",
        service=os.getenv("APP_NAME", "day13-observability-lab"),
        env=os.getenv("APP_ENV", "dev"),
        payload={"tracing_enabled": tracing_enabled()},
    )
    if tracing_enabled():
        try:
            from langfuse import get_client
            langfuse = get_client()
            if langfuse.auth_check():
                log.info("langfuse_auth_success", host=os.getenv("LANGFUSE_HOST"))
                print("Langfuse client is authenticated and ready!")
            else:
                log.error("langfuse_auth_failed", host=os.getenv("LANGFUSE_HOST"))
                print("Authentication failed. Please check your credentials and host.")
        except Exception as e:
            log.error("langfuse_auth_error", error=str(e))
            print(f"Error checking Langfuse authentication: {e}")


@app.get("/health")
async def health() -> dict:
    return {"ok": True, "tracing_enabled": tracing_enabled(), "incidents": status()}


@app.get("/metrics")
async def metrics() -> dict:
    return snapshot()


@app.get("/logs", response_class=HTMLResponse)
async def logs_visualizer() -> HTMLResponse:
    template_path = Path(__file__).parent / "templates" / "logs.html"
    if not template_path.exists():
        raise HTTPException(status_code=404, detail="Template not found")
    return HTMLResponse(content=template_path.read_text(encoding="utf-8"))


@app.get("/api/logs")
async def get_logs_api() -> list[dict]:
    log_file = Path("data/logs.jsonl")
    if not log_file.exists():
        return []
    logs = []
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        logs.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return logs[::-1]


@app.get("/api/alerts")
async def get_alerts_api() -> list[dict]:
    metrics_snapshot = snapshot()
    rules_path = Path("config/alert_rules.yaml")
    if not rules_path.exists():
        return []
    try:
        with open(rules_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    
    alerts_list = data.get("alerts", [])
    results = []
    
    total_reqs = metrics_snapshot.get("traffic", 0)
    total_errors = sum(metrics_snapshot.get("error_breakdown", {}).values())
    error_rate_pct = (total_errors / total_reqs * 100) if total_reqs > 0 else 0.0
    
    incident_status = status()
    
    for rule in alerts_list:
        name = rule.get("name")
        cond = rule.get("condition")
        firing = False
        current_value = "N/A"
        
        if name == "high_latency_p95":
            p95 = metrics_snapshot.get("latency_p95", 0.0)
            firing = p95 > 2000 or incident_status.get("rag_slow", False)
            current_value = f"p95 = {p95}ms (incident active: {incident_status.get('rag_slow', False)})"
        elif name == "high_error_rate":
            firing = error_rate_pct > 5.0 or incident_status.get("tool_fail", False)
            current_value = f"error_rate = {error_rate_pct:.1f}% (incident active: {incident_status.get('tool_fail', False)})"
        elif name == "cost_budget_spike":
            avg_cost = metrics_snapshot.get("avg_cost_usd", 0.0)
            firing = incident_status.get("cost_spike", False) or avg_cost > 0.005
            current_value = f"avg_cost = {avg_cost:.6f} USD (incident active: {incident_status.get('cost_spike', False)})"
        elif name == "low_quality_score":
            quality_avg = metrics_snapshot.get("quality_avg", 0.0)
            firing = quality_avg > 0 and quality_avg < 0.75
            current_value = f"quality_avg = {quality_avg:.4f} (SLO target: > 0.75)"
        elif name == "slo_breach_latency_window":
            p99 = metrics_snapshot.get("latency_p99", 0.0)
            firing = p99 > 5000 or incident_status.get("rag_slow", False)
            current_value = f"p99 = {p99}ms (SLO breach threshold: 5000ms)"

        results.append({
            "name": name,
            "severity": rule.get("severity"),
            "condition": cond,
            "type": rule.get("type"),
            "owner": rule.get("owner"),
            "runbook": rule.get("runbook"),
            "firing": firing,
            "current_value": current_value
        })
    return results


@app.post("/chat", response_model=ChatResponse)
async def chat(request: Request, body: ChatRequest) -> ChatResponse:
    # Enrich logs with request context (user_id_hash, session_id, feature, model, env)
    bind_contextvars(
        user_id_hash=hash_user_id(body.user_id),
        session_id=body.session_id,
        feature=body.feature,
        model=agent.model,
        env=os.getenv("APP_ENV", "dev"),
    )
    
    log.info(
        "request_received",
        service="api",
        payload={"message_preview": summarize_text(body.message)},
    )
    try:
        result = agent.run(
            user_id=body.user_id,
            feature=body.feature,
            session_id=body.session_id,
            message=body.message,
        )
        log.info(
            "response_sent",
            service="api",
            latency_ms=result.latency_ms,
            tokens_in=result.tokens_in,
            tokens_out=result.tokens_out,
            cost_usd=result.cost_usd,
            payload={"answer_preview": summarize_text(result.answer)},
        )
        return ChatResponse(
            answer=result.answer,
            correlation_id=request.state.correlation_id,
            latency_ms=result.latency_ms,
            tokens_in=result.tokens_in,
            tokens_out=result.tokens_out,
            cost_usd=result.cost_usd,
            quality_score=result.quality_score,
        )
    except Exception as exc:  # pragma: no cover
        error_type = type(exc).__name__
        record_error(error_type)
        log.error(
            "request_failed",
            service="api",
            error_type=error_type,
            payload={"detail": str(exc), "message_preview": summarize_text(body.message)},
        )
        raise HTTPException(status_code=500, detail=error_type) from exc


@app.post("/incidents/{name}/enable")
async def enable_incident(name: str) -> JSONResponse:
    try:
        enable(name)
        log.warning("incident_enabled", service="control", payload={"name": name})
        return JSONResponse({"ok": True, "incidents": status()})
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/incidents/{name}/disable")
async def disable_incident(name: str) -> JSONResponse:
    try:
        disable(name)
        log.warning("incident_disabled", service="control", payload={"name": name})
        return JSONResponse({"ok": True, "incidents": status()})
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/docs/{filename:path}")
async def get_docs(filename: str) -> FileResponse:
    file_path = Path("docs") / filename
    if file_path.is_file():
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="File not found")

