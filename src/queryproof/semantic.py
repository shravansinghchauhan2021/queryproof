"""Semantic layer and its search. Vector, full-text and hybrid (rank fusion) modes can be compared with run_eval.py --recall."""
import re
from functools import lru_cache
import psycopg, yaml
from .config import ROOT, settings

@lru_cache
def layer():
    return yaml.safe_load((ROOT / "semantic" / "layer.yaml").read_text(encoding="utf-8"))

def documents():
    for kind in ("rules", "metrics", "examples"):
        for d in layer()[kind]:
            yield {"kind": kind, **d}

@lru_cache
def _embedder():
    from fastembed import TextEmbedding
    return TextEmbedding("BAAI/bge-small-en-v1.5")

def embed(texts, query=False):
    m = _embedder()
    vecs = m.query_embed(texts) if query else m.embed(texts)
    return ["[" + ",".join(f"{x:.6f}" for x in v) + "]" for v in vecs]

def index(conn):
    docs = list(documents())
    vecs = embed([f"{d['title']}. {d['body']}" for d in docs])
    with conn.cursor() as cur:
        cur.execute("DELETE FROM kb.docs")
        cur.executemany("INSERT INTO kb.docs (id, kind, title, body, embedding) VALUES (%s,%s,%s,%s,%s::vector)",
                        [(d["id"], d["kind"], d["title"], d["body"], v) for d, v in zip(docs, vecs)])
    return len(docs)

SEARCH = """
WITH v AS (SELECT id, row_number() OVER (ORDER BY embedding <=> %(vec)s::vector) r FROM kb.docs LIMIT 20),
     t AS (SELECT id, row_number() OVER (ORDER BY ts_rank_cd(tsv, q) DESC) r
           FROM kb.docs, to_tsquery('english', %(ts)s) q WHERE tsv @@ q LIMIT 20)
SELECT d.id, d.title, d.body,
       COALESCE(%(wv)s / (60.0 + v.r), 0) + COALESCE(%(wt)s / (60.0 + t.r), 0) AS score
FROM kb.docs d LEFT JOIN v USING (id) LEFT JOIN t USING (id)
WHERE v.id IS NOT NULL OR t.id IS NOT NULL ORDER BY score DESC LIMIT %(k)s"""

def search(question, k=8, mode="vector"):  # vector beat hybrid on the development questions
    words = sorted(set(re.findall(r"[a-z]{3,}", question.lower()))) or ["order"]
    params = {"vec": embed([question], query=True)[0], "ts": " | ".join(words), "k": k,
              "wv": 0.0 if mode == "text" else 1.0, "wt": 0.0 if mode == "vector" else 1.0}
    with psycopg.connect(settings.admin_database_url) as conn:
        rows = conn.execute(SEARCH, params).fetchall()
    return [{"id": r[0], "title": r[1], "body": r[2]} for r in rows if r[3] > 0]

def with_valid_orders_rule(docs):
    """Many definitions say "valid orders". If search found one of them but not the rule that defines it, add the rule."""
    rule = next(d for d in documents() if d["id"] == "rule.valid_orders")
    if any("valid order" in d["body"] for d in docs) and rule["id"] not in [d["id"] for d in docs]:
        return docs + [{k: rule[k] for k in ("id", "title", "body")}]
    return docs

if __name__ == "__main__":
    with psycopg.connect(settings.admin_database_url) as c:
        print("indexed", index(c), "documents")
