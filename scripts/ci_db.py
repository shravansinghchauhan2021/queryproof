"""Empty schema and read-only role for CI."""
import os, pathlib, psycopg
with psycopg.connect(os.environ["ADMIN_DATABASE_URL"]) as c:
    c.execute((pathlib.Path(__file__).parents[1] / "db" / "schema.sql").read_text())
    c.execute("CREATE ROLE qp_reader LOGIN PASSWORD 'reader_ci_only'")
    for s in ("ALTER ROLE qp_reader SET default_transaction_read_only = on", "ALTER ROLE qp_reader SET search_path = shop",
              "GRANT USAGE ON SCHEMA shop TO qp_reader", "GRANT SELECT ON ALL TABLES IN SCHEMA shop TO qp_reader"):
        c.execute(s)
