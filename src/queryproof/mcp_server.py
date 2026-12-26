"""The same checked tools for any MCP client. Run: python -m queryproof.mcp_server"""
import json
from mcp.server import MCPServer
from . import semantic
from .executor import run, schema_text
from .sqlguard import TABLES, check_safe, warnings

server = MCPServer("queryproof", instructions="Look up business definitions with search_metrics before writing SQL for run_query.")

@server.tool()
def search_metrics(question: str) -> str:
    """Find business definitions and rules that apply to a question."""
    return json.dumps(semantic.search(question, 5), ensure_ascii=False)

@server.tool()
def describe_table(table: str) -> str:
    """List the columns of one table."""
    if table not in TABLES:
        return "Unknown table. Available: " + ", ".join(sorted(TABLES))
    return next(l for l in schema_text().splitlines() if l.startswith(table + "("))

@server.tool()
def run_query(sql: str) -> str:
    """Run one read-only PostgreSQL SELECT. Returns up to 100 rows and any warnings about likely mistakes."""
    try:
        notes, r = warnings(check_safe(sql)), run(sql)
    except Exception as e:
        return json.dumps({"error": str(e)[:500]})
    return json.dumps({"columns": r.columns, "rows": [[None if c is None else str(c) for c in x] for x in r.rows[:100]],
                       "row_count": len(r.rows), "warnings": notes}, ensure_ascii=False)

if __name__ == "__main__":
    server.run()
