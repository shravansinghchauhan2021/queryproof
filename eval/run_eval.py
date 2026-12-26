"""Example: python eval/run_eval.py --variants A B C D --split dev --repeats 1"""
import argparse, collections, json, math, pathlib, statistics as st, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from testset import gold_rows, load
from queryproof import llm, semantic
from queryproof.agent import answer, explain, ungrounded
from queryproof.compare import equal
from queryproof.executor import run

OUT = pathlib.Path(__file__).parent / "results"

GOLD = {}  # reference rows, read once before the run

def wilson(k, n, z=1.96):
    if not n: return 0, 0
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)

def one(job):
    item, variant, rep = job
    base = {"id": item["id"], "type": item["type"], "variant": variant, "rep": rep, "expect": item["expect"]}
    try:
        r = answer(item["q"], variant)
    except llm.BudgetExceeded:
        raise
    except Exception as e:
        return {**base, "ok": False, "decision": "crash", "message": repr(e)[:300], "cost": 0, "ms": 0, "rows": None}
    ok = r["decision"] == item["expect"]
    if ok and item["expect"] == "answer":
        ok = equal(GOLD[item["id"]], r["result"].rows)
    return {**base, "ok": ok, "decision": r["decision"], "message": r["message"], "sql": r["sql"], "attempts": r["attempts"],
            "agreement": r["agreement"], "cost": r["usage"].cost_usd, "tokens": r["usage"].prompt_tokens + r["usage"].completion_tokens,
            "ms": r["latency_ms"], "rows": [[str(c) for c in x] for x in r["result"].rows[:40]]}

def recall(items):
    for mode in ("vector", "text", "hybrid"):
        hits = [len(set(i["needs"]) & {d["id"] for d in semantic.search(i["q"], 5, mode)}) / len(i["needs"]) for i in items if i.get("needs")]
        print(f"recall@5 {mode:7} {100 * st.mean(hits):.1f}%  (n={len(hits)})")

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--variants", nargs="+", default=["A", "B", "C", "D"])
    a.add_argument("--split", default="dev", choices=["dev", "test"])
    a.add_argument("--repeats", type=int, default=1)
    a.add_argument("--workers", type=int, default=8)
    a.add_argument("--resume", help="results file name to continue")
    a.add_argument("--recall", action="store_true")
    a.add_argument("--explain", action="store_true", help="also check that explanations only use numbers from the result")
    x = a.parse_args()
    items = [i for i in load() if i["split"] == x.split]
    if x.recall:
        return recall(items)
    GOLD.update({i["id"]: gold_rows(i, run(i["sql"]).rows) for i in items if i["sql"]})
    OUT.mkdir(exist_ok=True)
    path = OUT / (x.resume or f"{x.split}-{time.strftime('%Y%m%d-%H%M%S')}.jsonl")
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []
    llm.total.cost_usd = sum(r["cost"] for r in rows)
    done = {(r["id"], r["variant"], r["rep"]) for r in rows}
    jobs = [(i, v, r) for r in range(x.repeats) for i in items for v in x.variants if (i["id"], v, r) not in done]
    stopped = 0
    with ThreadPoolExecutor(x.workers) as ex, open(path, "a", encoding="utf-8") as f:
        for fut in as_completed([ex.submit(one, j) for j in jobs]):
            try:
                rows.append(fut.result())
            except llm.BudgetExceeded:
                stopped += 1; continue
            f.write(json.dumps(rows[-1]) + "\n"); f.flush()
    if stopped: print(f"STOPPED BY THE COST CAP: {stopped} answers missing. Continue with --resume {path.name}")
    kinds = list(dict.fromkeys(i["type"] for i in items))
    print("variant  correct  95% interval   " + " ".join(f"{k:>8}" for k in kinds) + "   same x-run   p50 s  p95 s  $/question")
    for v in x.variants:
        R = [r for r in rows if r["variant"] == v]
        k = sum(r["ok"] for r in R)
        # interval uses the number of distinct questions; repeats are not independent evidence
        lo, hi = wilson(k / x.repeats, len(items))
        by = [f"{100 * st.mean(r['ok'] for r in R if r['type'] == t):7.0f}%" for t in kinds]
        groups = collections.defaultdict(set)
        for r in R: groups[r["id"]].add(json.dumps([r["decision"], r["rows"]]))
        stable = f"{100 * st.mean(len(g) == 1 for g in groups.values()):.0f}%" if x.repeats > 1 else "n/a"
        ms = sorted(r["ms"] for r in R)
        print(f"{v:7}  {100 * k / len(R):5.1f}%  {lo:4.0f}-{hi:.0f}%      " + " ".join(by) +
              f"   {stable:>8}   {ms[len(ms) // 2] / 1000:5.1f}  {ms[int(.95 * (len(ms) - 1))] / 1000:5.1f}  {st.mean(r['cost'] for r in R):.5f}")
    if x.explain:
        good = n = 0
        for i in [i for i in items if i["expect"] == "answer"][:25]:
            res = run(i["sql"]); out, _ = explain(i["q"], res); n += 1
            good += not ungrounded(out["answer"], i["q"], res)
        print(f"explanations with only grounded numbers: {good}/{n}")
    print(f"total cost ${llm.total.cost_usd:.4f}, calls {llm.total.calls}, saved {path.name}")

if __name__ == "__main__":
    main()
