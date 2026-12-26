"""Creates the read-only role used for the BIRD benchmark."""
import os, psycopg
from psycopg import sql
base, pw = os.environ["BIRD_ADMIN_URL"], os.environ.get("READER_PASSWORD") or "reader_local_only"
with psycopg.connect(base + "/postgres", autocommit=True) as c:
    if not c.execute("SELECT 1 FROM pg_roles WHERE rolname='bird_reader'").fetchone():
        c.execute("CREATE ROLE bird_reader LOGIN")
    c.execute(sql.SQL("ALTER ROLE bird_reader PASSWORD {}").format(sql.Literal(pw)))
    c.execute("ALTER ROLE bird_reader SET default_transaction_read_only = on")
    c.execute("ALTER ROLE bird_reader SET statement_timeout = '30s'")
    dbs = [r[0] for r in c.execute("SELECT datname FROM pg_database WHERE NOT datistemplate AND datname <> 'postgres' ORDER BY 1")]
for d in dbs:
    with psycopg.connect(f"{base}/{d}") as c:
        c.execute("GRANT SELECT ON ALL TABLES IN SCHEMA public TO bird_reader")
        print(f"{d:26}{c.execute('SELECT count(*) FROM information_schema.tables WHERE table_schema=%s', ('public',)).fetchone()[0]:>4} tables")
    with psycopg.connect(f"{base}/{d}", autocommit=True) as c:
        c.execute("ANALYZE")  # the image is restored without planner statistics, which makes some queries very slow
