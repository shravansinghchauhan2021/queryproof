"""Decides whether two results are the same answer. Extra columns and row order are allowed."""
import datetime as dt
from decimal import Decimal

def norm(v):
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float, Decimal)):
        return float(v)
    if isinstance(v, dt.datetime):
        return v.date().isoformat() if v.time() == dt.time() else v.isoformat()
    if isinstance(v, dt.date):
        return v.isoformat()
    s = str(v).strip().lower()
    return s + "-01" if len(s) == 7 and s[4] == "-" and s.replace("-", "").isdigit() else s

def same(a, b):
    if isinstance(a, float) and isinstance(b, float):
        return abs(a - b) <= max(0.011, 1e-4 * abs(a))  # rounding to 2 decimals is fine
    return a == b

def _rows_match(gold, pred):
    left = list(pred)
    for g in gold:
        hit = next((i for i, p in enumerate(left) if all(same(x, y) for x, y in zip(g, p))), None)
        if hit is None:
            return False
        left.pop(hit)
    return True

def equal(gold_rows, pred_rows) -> bool:
    if len(gold_rows) != len(pred_rows):
        return False
    if not gold_rows:
        return True
    gold = [tuple(map(norm, r)) for r in gold_rows]
    pred = [tuple(map(norm, r)) for r in pred_rows]
    n, m = len(gold[0]), len(pred[0])
    options = [[j for j in range(m) if _rows_match([(r[i],) for r in gold], [(r[j],) for r in pred])] for i in range(n)]
    def assign(i, used):
        if i == n:
            return _rows_match(gold, [tuple(r[j] for j in used) for r in pred])
        return any(assign(i + 1, used + [j]) for j in options[i] if j not in used)
    return assign(0, [])
