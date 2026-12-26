"""Load the Olist CSVs into PostgreSQL, then create the read-only role. Safe to re-run."""
import csv, os, pathlib
import psycopg
from psycopg import sql

ROOT = pathlib.Path(__file__).parents[1]
RAW = ROOT / "data" / "olist_raw"
FILES = [  # table, file; column order in the CSV matches the table
    ("customers", "olist_customers_dataset.csv"), ("sellers", "olist_sellers_dataset.csv"),
    ("category_translation", "product_category_name_translation.csv"),
    ("products", "olist_products_dataset.csv"), ("orders", "olist_orders_dataset.csv"),
    ("order_items", "olist_order_items_dataset.csv"), ("order_payments", "olist_order_payments_dataset.csv"),
    ("order_reviews", "olist_order_reviews_dataset.csv"),
]

def csv_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return sum(1 for _ in csv.reader(f)) - 1

def copy(cur, target, path):
    with open(path, encoding="utf-8-sig") as f, cur.copy(
        sql.SQL("COPY {} FROM STDIN WITH (FORMAT csv, HEADER true)").format(target)) as cp:
        while chunk := f.read(1 << 20):
            cp.write(chunk)

with psycopg.connect(os.environ["ADMIN_DATABASE_URL"]) as conn, conn.cursor() as cur:
    cur.execute((ROOT / "db" / "schema.sql").read_text())
    cur.execute("TRUNCATE shop.customers, shop.sellers, shop.category_translation, shop.products, shop.orders,"
                " shop.order_items, shop.order_payments, shop.order_reviews, shop.geolocation")
    bad = 0
    for table, name in FILES:
        copy(cur, sql.Identifier("shop", table), RAW / name)
        got = cur.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier("shop", table))).fetchone()[0]
        want = csv_rows(RAW / name)
        bad += got != want
        print(f"{table:22}{got:>9} rows  csv {want:>9}  {'ok' if got == want else 'MISMATCH'}")
    # The raw file has about a million points; keep one average point per zip prefix.
    cur.execute("CREATE TEMP TABLE g (zip text, lat float8, lng float8, city text, state char(2))")
    copy(cur, sql.Identifier("g"), RAW / "olist_geolocation_dataset.csv")
    cur.execute("INSERT INTO shop.geolocation SELECT zip, avg(lat), avg(lng), mode() WITHIN GROUP (ORDER BY city),"
                " mode() WITHIN GROUP (ORDER BY state) FROM g GROUP BY zip")
    print("geolocation zip prefixes", cur.execute("SELECT count(*) FROM shop.geolocation").fetchone()[0])
    pw = os.environ.get("READER_PASSWORD") or "reader_local_only"
    if not cur.execute("SELECT 1 FROM pg_roles WHERE rolname='qp_reader'").fetchone():
        cur.execute("CREATE ROLE qp_reader LOGIN")
    cur.execute(sql.SQL("ALTER ROLE qp_reader PASSWORD {}").format(sql.Literal(pw)))
    for s in ("ALTER ROLE qp_reader SET default_transaction_read_only = on",
              "ALTER ROLE qp_reader SET statement_timeout = '5s'",
              "ALTER ROLE qp_reader SET search_path = shop",
              "REVOKE ALL ON SCHEMA public FROM qp_reader",
              "GRANT USAGE ON SCHEMA shop TO qp_reader",
              "GRANT SELECT ON ALL TABLES IN SCHEMA shop TO qp_reader"):
        cur.execute(s)
    if bad:
        raise SystemExit("Row counts do not match; nothing was saved.")
with psycopg.connect(os.environ["ADMIN_DATABASE_URL"], autocommit=True) as conn:
    conn.execute("ANALYZE")
print("done")
