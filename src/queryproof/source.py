"""A database the agent may query: where it is, which tables are allowed, and how it is described."""
import json
from dataclasses import dataclass
from functools import lru_cache
import psycopg
from .config import ROOT, settings
from .executor import schema_text
from .sqlguard import TABLES

@dataclass(frozen=True)
class Source:
    name: str
    url: str
    tables: frozenset
    schema: str
    schema_text: str
    writer: str = ""        # system prompt; empty means the default one
    semantic: bool = False  # has business definitions to search
    lint: bool = False      # has the Olist-specific double-counting checks
    row_limit: int = 1000

@lru_cache
def shop() -> Source:
    return Source("shop", settings.reader_database_url, frozenset(TABLES), "shop", schema_text(), semantic=True, lint=True)

BIRD_WRITER = """You are a data science expert. Write one PostgreSQL SELECT query that answers the question.
Every question can be answered from the schema, so "decision" is always "answer" and "message" is empty.
- Output only what the question asks for: no missing and no extra columns or rows.
- Follow the evidence given with the question. Use exact table and column names from the schema.
- Do not round unless asked.
- Take care over joins that repeat rows, ties, duplicates and NULLs."""

@lru_cache(maxsize=None)
def bird(db: str) -> Source:
    text = json.loads((ROOT / "data" / "bird" / "postgresql.json").read_text(encoding="utf-8"))[db]
    with psycopg.connect(f"{settings.bird_admin_url}/{db}") as c:
        tables = frozenset(r[0].lower() for r in c.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"))
    return Source(db, f"{settings.bird_reader_url}/{db}", tables, "public", text, writer=BIRD_WRITER, row_limit=200_000)
