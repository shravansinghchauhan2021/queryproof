"""BIRD Mini-Dev (PostgreSQL), scored with strict execution accuracy: the two sets of rows must be identical.
  python eval/run_bird.py --check-gold           no model needed: are all reference queries allowed and unchanged?
  python eval/run_bird.py --variants A C --dev   50 questions, for development
  python eval/run_bird.py --variants A C D       all 500, for the final number
A = one prompt, C = checks and repair, D = C + voting. B is skipped: BIRD has no semantic layer to search."""
import argparse, collections, json, statistics as st, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from run_eval import OUT, wilson
from queryproof import llm
from queryproof.agent import answer
from queryproof.config import ROOT
from queryproof.executor import pool, run
from queryproof.source import bird

PUBLISHED = 58.6  # Claude Haiku 5.5, one fixed prompt, PostgreSQL; BIRD dataset card, read 2026-12-26

def load():
    with open(ROOT / "data" / "bird" / "mini_dev_postgresql.jsonl", encoding="utf-8") as f:
        return [json.loads(l) for l in f]

def as_set(rows):
    return {tuple(repr(c) if isinstance(c, (list, dict)) else c for c in r) for r in rows}

def raw(item):
    with pool(bird(item["db_id"]).url).connection() as c:
        return c.execute(item["SQL"].strip().rstrip(";"), prepare=False).fetchall()

def check(item):
    t = time.perf_counter()
    try:
        want = raw(item)
    except Exception as e:
        return item, "reference fails", str(e)[:160], time.perf_counter() - t
    try:
        r = run(item["SQL"], bird(item["db_id"]))
    except Exception as e:
        return item, "blocked", str(e)[:160], time.perf_counter() - t
    same = as_set(want) == as_set(r.rows) and not r.truncated
    return item, ("ok" if same else "changed") + ("" if want else " (empty)"), "", time.perf_counter() - t

def one(job):
    item, variant = job
    base = {"id": item["question_id"], "db": item["db_id"], "difficulty": item["difficulty"], "variant": variant}
    q = item["question"] + (f"\nEvidence: {item['evidence']}" if item["evidence"] else "")
    try:
        r = answer(q, variant, bird(item["db_id"]))
        ok = r["decision"] == "answer" and as_set(raw(item)) == as_set(r["result"].rows)
    except llm.BudgetExceeded:
        raise
    except Exception as e:
        return {**base, "ok": False, "decision": "crash", "message": repr(e)[:300], "cost": 0, "ms": 0}
    return {**base, "ok": ok, "decision": r["decision"], "message": r["message"], "sql": r["sql"], "attempts": r["attempts"],
            "agreement": r["agreement"], "cost": r["usage"].cost_usd, "ms": r["latency_ms"]}

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--variants", nargs="+", default=["A", "C", "D"], choices=["A", "C", "D"])
    a.add_argument("--dev", action="store_true"); a.add_argument("--check-gold", action="store_true")
    a.add_argument("--resume", help="results file name to continue")
    a.add_argument("--workers", type=int, default=8)
    x = a.parse_args()
    items = load()
    for db in sorted({i["db_id"] for i in items}): bird(db)
    if x.check_gold:
        with ThreadPoolExecutor(6) as ex:
            res = list(ex.map(check, items))
        print(collections.Counter(r[1] for r in res))
        for i, s, e, _ in res:
            if not s.startswith("ok"): print(i["question_id"], i["db_id"], s, e)
        print("slowest reference queries (s):", [round(t, 1) for t in sorted((r[3] for r in res), reverse=True)[:5]])
        return
    if x.dev: items = items[::10]
    OUT.mkdir(exist_ok=True)
    path = OUT / (x.resume or f"bird-{'dev' if x.dev else 'full'}-{time.strftime('%Y%m%d-%H%M%S')}.jsonl")
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
    llm.total.cost_usd = sum(r["cost"] for r in rows)  # money already spent counts towards the cap
    done = {(r["id"], r["variant"]) for r in rows}
    # question by question, so an early stop still leaves the versions comparable
    jobs = [(i, v) for i in items for v in x.variants if (i["question_id"], v) not in done]
    stopped = 0
    print("saving to", path.name, flush=True)
    with ThreadPoolExecutor(x.workers) as ex, open(path, "a", encoding="utf-8") as f:
        for n, fut in enumerate(as_completed([ex.submit(one, j) for j in jobs]), 1):
            try:
                rows.append(fut.result())
            except llm.BudgetExceeded:
                stopped += 1; continue
            f.write(json.dumps(rows[-1]) + "\n"); f.flush()
            if n % 100 == 0: print(f"{n}/{len(jobs)}  ${llm.total.cost_usd:.2f}", flush=True)
    if stopped: print(f"STOPPED BY THE COST CAP: {stopped} answers missing. Continue with --resume {path.name}")
    print(f"published single-prompt score for Claude Haiku 5.5: {PUBLISHED}%\nversion  EX      95% interval  p50 s  p95 s  $/question  crashes")
    for v in x.variants:
        R = [r for r in rows if r["variant"] == v]
        if not R: continue
        k = sum(r["ok"] for r in R); lo, hi = wilson(k, len(R)); ms = sorted(r["ms"] for r in R)
        print(f"{v:7}  {100 * k / len(R):5.1f}%  {lo:4.0f}-{hi:.0f}%       {ms[len(ms) // 2] / 1000:5.1f}  {ms[int(.95 * (len(ms) - 1))] / 1000:5.1f}  "
              f"{st.mean(r['cost'] for r in R):.5f}     {sum(r['decision'] == 'crash' for r in R)}")
    print(f"total cost ${llm.total.cost_usd:.4f}, saved {path.name}")

if __name__ == "__main__":
    main()
