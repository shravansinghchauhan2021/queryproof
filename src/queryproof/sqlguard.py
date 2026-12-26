"""Everything between a model-written query and the database."""
import sqlglot
from sqlglot import exp
from .semantic import layer

TABLES = {"customers", "geolocation", "sellers", "category_translation", "products", "orders",
          "order_items", "order_payments", "order_reviews"}
# Functions sqlglot does not know by name are refused unless listed here.
KNOWN_FUNCTIONS = {"to_char", "mode", "percentile_cont", "percentile_disc", "date_part", "age", "make_date",
                   "ntile", "width_bucket", "regexp_replace", "initcap", "btrim", "div", "corr", "bool_or", "bool_and"}
FORBIDDEN = tuple(getattr(exp, n) for n in (
    "Insert", "Update", "Delete", "Merge", "Create", "Drop", "Alter", "TruncateTable", "Command", "Copy",
    "Into", "Lock", "Set", "Grant", "Transaction", "Commit", "Rollback") if hasattr(exp, n))

class UnsafeSQL(ValueError):
    """The query breaks a safety rule and must never run."""

def check_safe(sql: str, tables=frozenset(TABLES), schema: str = "shop") -> exp.Expression:
    try:
        parsed = [p for p in sqlglot.parse(sql, read="postgres") if p is not None]
    except sqlglot.errors.SqlglotError as e:
        raise UnsafeSQL(f"SQL could not be parsed: {str(e)[:300]}") from e
    if len(parsed) != 1:
        raise UnsafeSQL("Exactly one statement is allowed.")
    tree = parsed[0]
    if not isinstance(tree, exp.Query):
        raise UnsafeSQL("Only SELECT queries are allowed.")
    for node in tree.walk():
        if isinstance(node, FORBIDDEN):
            raise UnsafeSQL(f"{type(node).__name__} is not allowed.")
        if isinstance(node, exp.Anonymous) and node.name.lower() not in KNOWN_FUNCTIONS:
            raise UnsafeSQL(f"Function {node.name} is not allowed.")
    ctes = {c.alias_or_name.lower() for c in tree.find_all(exp.CTE)}
    for t in tree.find_all(exp.Table):
        if isinstance(t.this, exp.Func):  # e.g. generate_series(...) in FROM
            continue
        name, db = t.name.lower(), t.db.lower()
        if t.catalog or db not in ("", schema) or (name not in tables and (db or name not in ctes)):
            raise UnsafeSQL(f"Table {t.sql()} is not available. Tables: {', '.join(sorted(tables))}.")
    return tree

def warnings(tree: exp.Expression) -> list[str]:
    """Queries that run but are probably wrong."""
    out, many = [], set(layer()["many_per_order"])
    for sel in tree.find_all(exp.Select):
        frm = sel.args.get("from_") or sel.args.get("from")
        sources = ([frm.this] if frm else []) + [j.this for j in sel.args.get("joins") or []]
        direct = {s.name.lower() for s in sources if isinstance(s, exp.Table)} & many
        aggregates = [a for a in sel.find_all(exp.Sum, exp.Avg, exp.Count)
                      if a.find_ancestor(exp.Select) is sel and not a.find(exp.Distinct)]
        if len(direct) > 1 and aggregates:
            out.append(f"{' and '.join(sorted(direct))} are joined before aggregating, which repeats rows and double "
                       "counts. Aggregate each to one row per order_id in its own CTE first.")
        for s in sel.find_all(exp.Sum):
            if s.this.name.lower() == "order_item_id":
                out.append("order_item_id is a position number, not a quantity. Count rows instead.")
        for c in sel.find_all(exp.Count):
            if c.find(exp.Distinct) and any(x.name.lower() == "customer_id" for x in c.find_all(exp.Column)):
                out.append("customer_id is new for every order. Count customer_unique_id to count people.")
    return list(dict.fromkeys(out))
