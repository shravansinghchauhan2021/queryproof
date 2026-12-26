import collections, datetime as dt, json, logging, math, time
from pathlib import Path
from decimal import Decimal
import psycopg
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from . import llm
from .agent import answer, explain
from .config import ROOT, settings

app = FastAPI(title="QueryProof", version="1.0")
settings.max_run_cost_usd = math.inf  # the per-run cap is for evaluation; the API uses the daily budget below
EXAMPLES = ["Show monthly revenue for 2017.", "Which 5 customer states have the longest average delivery time in days?",
            "What is the repeat customer rate?", "What is our profit margin by category?"]
PER_MINUTE = 6
_hits: dict[str, collections.deque] = collections.defaultdict(collections.deque)
_cache: dict[str, dict] = {}

class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=400)

def _plain(v):
    if isinstance(v, Decimal): return float(v)
    if isinstance(v, (dt.datetime, dt.date)): return v.isoformat()
    return v

def _limit(ip):
    q, now = _hits[ip], time.time()
    while q and now - q[0] > 60: q.popleft()
    if len(q) >= PER_MINUTE:
        raise HTTPException(429, "Too many questions. Please wait a minute.", headers={"Retry-After": "60"})
    q.append(now)

def _spent_today(conn):
    return float(conn.execute("SELECT COALESCE(SUM(cost_usd),0) FROM ops.traces WHERE created_at >= date_trunc('day', now())").fetchone()[0])

@app.get("/api/health")
def health():
    with psycopg.connect(settings.admin_database_url) as c:
        return {"ok": True, "orders": c.execute("SELECT count(*) FROM shop.orders").fetchone()[0], "model": settings.llm_model}

@app.get("/api/examples")
def examples():
    return EXAMPLES

@app.post("/api/ask")
def ask(body: Ask, request: Request):
    key = " ".join(body.question.lower().split())
    if key in _cache:
        return {**_cache[key], "cached": True}
    _limit(request.headers.get("x-forwarded-for", request.client.host).split(",")[0].strip())
    with psycopg.connect(settings.admin_database_url) as conn:
        if _spent_today(conn) >= settings.daily_demo_budget_usd:
            raise HTTPException(503, "The demo has used its budget for today. Saved example answers still work.")
        t = time.perf_counter()
        try:
            r = answer(body.question, "C")
            note = {"answer": r["message"], "chart": "none", "x": "", "y": ""}
            if r["decision"] == "error":
                note["answer"] = "I could not produce a query that passed the checks, so I am not showing a number."
            elif r["decision"] == "answer":
                note, u = explain(body.question, r["result"]); r["usage"].add(u)
        except Exception:
            logging.exception("ask failed")
            raise HTTPException(502, "The language model did not respond properly. Please try again.")
        ms, use, res = round((time.perf_counter() - t) * 1000), r["usage"], r["result"]
        conn.execute("INSERT INTO ops.traces (variant,question,status,sql,attempts,latency_ms,prompt_tokens,completion_tokens,cost_usd,steps)"
                     " VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", ("C", body.question, r["decision"], r["sql"], r["attempts"], ms,
                     use.prompt_tokens, use.completion_tokens, use.cost_usd, json.dumps(r["steps"])))
    out = {"decision": r["decision"], **note, "sql": r["sql"], "assumptions": r["assumptions"], "columns": res.columns,
           "rows": [[_plain(c) for c in x] for x in res.rows[:200]], "truncated": res.truncated or len(res.rows) > 200,
           "repairs": [x for s in r["steps"] for x in s.get("repairs", [])], "found": next(s["found"] for s in r["steps"] if s["step"] == "retrieve"),
           "latency_ms": ms, "cost_usd": use.cost_usd, "cached": False}
    if r["decision"] != "error" and len(_cache) < 500:
        _cache[key] = out
    return out

WEB = next((p for p in (Path("/srv/web"), ROOT / "web" / "dist") if p.exists()), None)
if WEB:
    app.mount("/", StaticFiles(directory=WEB, html=True))
