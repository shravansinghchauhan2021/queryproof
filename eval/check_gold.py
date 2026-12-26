"""Runs every reference query and writes a sheet for a human to review."""
import collections, pathlib, re
from testset import load
from queryproof.executor import run
from queryproof.sqlguard import check_safe, warnings
items, bad, lines = load(), 0, ["# Reference answers to check by hand", ""]
print(collections.Counter((i["type"], i["split"]) for i in items), len(items))
for it in items:
    lines += [f"## {it['id']} ({it['split']})", f"**{it['q']}**", ""]
    if not it["sql"]:
        lines += [f"Expected behaviour: {it['expect']}", ""]; continue
    try:
        r, w = run(it["sql"]), warnings(check_safe(it["sql"]))
    except Exception as e:
        bad += 1; print("FAIL", it["id"], str(e)[:200]); continue
    if not r.rows or any(v is None for row in r.rows for v in row) or r.truncated: print("NULL/EMPTY", it["id"], r.rows[:3])
    if w: print("WARN", it["id"], w)
    m = re.search(r"LIMIT (\d+)$", it["sql"])
    if m:  # a tie at the cut-off would make the reference answer arbitrary
        n = int(m[1]); more = run(re.sub(r"LIMIT \d+$", f"LIMIT {n + 1}", it["sql"])).rows
        if len(more) > n and more[n][-1] == more[n - 1][-1]: print("TIE", it["id"], more[n - 1:])
    print(it["id"], len(r.rows), [str(x)[:34] for x in r.rows[0]])
    lines += ["```sql", it["sql"], "```", f"{len(r.rows)} row(s): " + "; ".join(" | ".join(map(str, x)) for x in r.rows[:12]), "", "- [ ] checked", ""]
pathlib.Path(__file__).with_name("GOLD_REVIEW.md").write_text("\n".join(lines), encoding="utf-8")
print("failed", bad)
