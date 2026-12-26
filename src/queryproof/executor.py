"""Runs checked queries as the read-only role."""
from dataclasses import dataclass, field
from functools import lru_cache
import psycopg
from psycopg_pool import ConnectionPool
from .config import settings
from .sqlguard import check_safe

@dataclass
class Result:
    columns: list = field(default_factory=list)
    rows: list = field(default_factory=list)
    truncated: bool = False

@lru_cache(maxsize=None)
def pool(url: str):
    return ConnectionPool(url, min_size=0, max_size=12, open=True)

def run(sql: str, source=None) -> Result:
    from .source import shop
    src = source or shop()
    check_safe(sql, src.tables, src.schema)  # always, whoever the caller is
    body = sql.strip().rstrip(";")
    with pool(src.url).connection() as conn, conn.cursor() as cur:
        cur.execute(f"SELECT * FROM (\n{body}\n) AS q LIMIT {src.row_limit + 1}", prepare=False)
        rows = cur.fetchall()
        return Result([d.name for d in cur.description], rows[:src.row_limit], len(rows) > src.row_limit)

@lru_cache
def schema_text() -> str:
    q = """SELECT table_name, string_agg(column_name || ' ' || data_type, ', ' ORDER BY ordinal_position)
           FROM information_schema.columns WHERE table_schema = 'shop' GROUP BY 1 ORDER BY 1"""
    with psycopg.connect(settings.admin_database_url) as conn:
        return "\n".join(f"{t}({c})" for t, c in conn.execute(q))
