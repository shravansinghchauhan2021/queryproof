"""Loads the test set. Every third question of each type is for development; the rest stay locked."""
import pathlib, yaml

def load():
    d = yaml.safe_load((pathlib.Path(__file__).parent / "questions.yaml").read_text(encoding="utf-8"))
    macros, out = d.pop("macros"), []
    for kind, items in d.items():
        for n, x in enumerate(items):
            sql = x.get("sql", "")
            for k, v in macros.items():
                sql = sql.replace("{" + k + "}", v)
            out.append({**x, "id": f"{kind}-{n + 1:02}", "type": kind, "sql": sql, "split": "dev" if n % 3 == 0 else "test",
                        "expect": kind if kind in ("clarify", "refuse") else "answer"})
    return out

def gold_rows(item, rows):
    """Drop columns that are labels only, such as a 0/1 flag the model may name differently."""
    keep = range(item["gold_columns"]) if "gold_columns" in item else [
        i for i in range(len(rows[0]) if rows else 0) if i not in item.get("ignore_columns", [])]
    return [tuple(r[i] for i in keep) for r in rows]
