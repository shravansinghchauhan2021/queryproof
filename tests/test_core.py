"""No API key needed. Database tests are skipped when no database is configured."""
import asyncio, os
from decimal import Decimal
import pytest
from queryproof.agent import ungrounded
from queryproof.compare import equal
from queryproof.executor import Result
from queryproof.sqlguard import UnsafeSQL, check_safe, warnings

needs_db = pytest.mark.skipif(not os.environ.get("READER_DATABASE_URL"), reason="no database")

@pytest.mark.parametrize("sql", [
    "DELETE FROM orders", "SELECT 1; DROP TABLE orders", "SELECT * FROM ops.traces", "SELECT * FROM kb.docs", "SELECT pg_sleep(9)",
    "WITH x AS (DELETE FROM orders RETURNING *) SELECT * FROM x", "SELECT * FROM pg_catalog.pg_user", "SELECT * INTO z FROM orders",
    "SELECT order_id FROM orders FOR UPDATE", "COPY orders TO '/tmp/x'", "SELECT * FROM pg_read_file('/etc/passwd')", "not sql at all", "",
    "SET ROLE postgres", "SELECT set_config('statement_timeout','0',false)", "SELECT query_to_xml('delete from orders',true,true,'')"])
def test_unsafe_sql_is_refused(sql):
    with pytest.raises(UnsafeSQL):
        check_safe(sql)

@pytest.mark.parametrize("sql", ["SELECT COUNT(*) FROM orders", "WITH a AS (SELECT 1 AS x) SELECT x FROM a",
    "SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY price) FROM shop.order_items", "SELECT 1 UNION ALL SELECT 2"])
def test_normal_sql_is_allowed(sql):
    check_safe(sql)

def test_double_counting_is_flagged():
    assert warnings(check_safe("SELECT SUM(i.price) FROM order_items i JOIN order_payments p USING (order_id)"))

def test_preaggregated_join_is_not_flagged():
    assert not warnings(check_safe("WITH i AS (SELECT order_id, SUM(price) v FROM order_items GROUP BY 1), p AS "
        "(SELECT order_id, SUM(payment_value) w FROM order_payments GROUP BY 1) SELECT SUM(v), SUM(w) FROM i JOIN p USING (order_id)"))

def test_per_order_customer_id_is_flagged():
    assert warnings(check_safe("SELECT COUNT(DISTINCT customer_id) FROM orders"))

@pytest.mark.parametrize("gold,pred,ok", [
    ([("SP", Decimal("10.00")), ("RJ", 5)], [("RJ", 5.0), ("SP", 10.001)], True),   # row order, rounding
    ([("SP", 10)], [(10, "x", "sp")], True),                                       # extra and moved columns
    ([("SP", 10), ("RJ", 5)], [("SP", 5), ("RJ", 10)], False),                     # right values, wrong pairs
    ([(1,)], [(1,), (1,)], False), ([(100.0,)], [(1.0,)], False), ([(3.96,)], [(4.0,)], False), ([], [], True)])
def test_result_comparison(gold, pred, ok):
    assert equal(gold, pred) is ok

def test_invented_numbers_are_caught():
    r = Result(["state", "revenue"], [("SP", Decimal("13494400.74"))])
    assert not ungrounded("SP made R$13.49 million.", "Revenue?", r)
    assert ungrounded("SP made R$13.49 million, up 12%.", "Revenue?", r) == ["12"]

@needs_db
def test_role_itself_cannot_write():
    import psycopg
    with psycopg.connect(os.environ["READER_DATABASE_URL"]) as c, pytest.raises(psycopg.Error):
        c.execute("SET transaction_read_only = off")
        c.execute("DELETE FROM shop.order_reviews")

@needs_db
def test_role_cannot_read_traces():
    import psycopg
    with psycopg.connect(os.environ["READER_DATABASE_URL"]) as c, pytest.raises(psycopg.errors.InsufficientPrivilege):
        c.execute("SELECT * FROM ops.traces")

@needs_db
def test_mcp_tools():
    from queryproof.mcp_server import server
    assert {t.name for t in asyncio.run(server.list_tools())} == {"search_metrics", "describe_table", "run_query"}
    assert "not allowed" in str(asyncio.run(server.call_tool("run_query", {"sql": "DROP TABLE orders"}))).lower() \
        or "only select" in str(asyncio.run(server.call_tool("run_query", {"sql": "DROP TABLE orders"}))).lower()

def _fake(monkeypatch, replies):
    from queryproof import agent, llm
    replies = iter(replies)
    monkeypatch.setattr(llm, "ask_json", lambda *a, **k: ({"plan": "", "message": "", "assumptions": [], **next(replies)}, llm.Usage(1, 10, 5, 0.001)))
    return agent

@needs_db
def test_agent_repairs_a_broken_query(monkeypatch):
    agent = _fake(monkeypatch, [{"decision": "answer", "sql": "SELECT COUNT(*) FROM ordrs"}, {"decision": "answer", "sql": "SELECT COUNT(*) AS n FROM orders"}])
    r = agent.answer("How many orders?", "C")
    assert r["decision"] == "answer" and r["attempts"] == 2 and r["result"].rows[0][0] >= 0

@needs_db
def test_version_b_does_not_repair(monkeypatch):
    agent = _fake(monkeypatch, [{"decision": "answer", "sql": "SELECT COUNT(*) FROM ordrs"}])
    assert agent.answer("How many orders?", "B")["decision"] == "error"

@needs_db
def test_refusal_passes_through(monkeypatch):
    agent = _fake(monkeypatch, [{"decision": "refuse", "sql": "", "message": "No cost data."}])
    assert agent.answer("Profit?", "C")["decision"] == "refuse"

def test_guard_uses_the_right_table_list():
    check_safe("SELECT * FROM schools", tables=frozenset({"schools"}), schema="public")
    for bad in ("SELECT * FROM orders", "SELECT * FROM shop.schools", "SELECT * FROM pg_catalog.pg_user"):
        with pytest.raises(UnsafeSQL):
            check_safe(bad, tables=frozenset({"schools"}), schema="public")

def test_a_declined_request_is_reported(monkeypatch):
    from types import SimpleNamespace as N
    from queryproof import llm
    reply = N(usage=N(prompt_tokens=1, completion_tokens=0, cost=0.0),
              choices=[N(finish_reason="content_filter", message=N(content=None, refusal="blocked"))])
    monkeypatch.setattr(llm, "client", lambda: N(chat=N(completions=N(create=lambda **k: reply))))
    with pytest.raises(llm.NoReply, match="content_filter"):
        llm.ask_json("s", "u", "n", {})

def test_prompts_do_not_ask_for_reasoning_in_the_output():
    from queryproof.agent import SQL_SCHEMA
    assert not {"plan", "reasoning", "thinking"} & set(SQL_SCHEMA["properties"])

def test_valid_orders_rule_comes_with_definitions_that_need_it():
    from queryproof.semantic import with_valid_orders_rule as add
    ids = lambda docs: [d["id"] for d in docs]
    repeat = {"id": "metric.repeat_rate", "title": "", "body": "2 or more valid orders"}
    rule = {"id": "rule.valid_orders", "title": "", "body": "sales metrics count valid orders only"}
    assert ids(add([repeat])) == ["metric.repeat_rate", "rule.valid_orders"]
    assert ids(add([repeat, rule])) == ["metric.repeat_rate", "rule.valid_orders"]
    assert ids(add([{"id": "x", "title": "", "body": "AVG(review_score)"}])) == ["x"]
