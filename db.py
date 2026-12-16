
import calendar
import csv
import os
import sqlite3
import sys


TABLES = [
    "stores", "suppliers", "supplier_phones", "medicines",
    "batches", "purchase_invoices", "purchase_lines", "stock",
    "customers", "bills", "bill_items", "h1_register"
]


def connect(db_path):
    """Open database with foreign keys enabled."""
    con = sqlite3.connect(db_path, isolation_level=None)
    con.execute("PRAGMA foreign_keys = ON")
    return con


def run_script(con, sql_path):
    """Run every statement in a SQL file."""
    with open(sql_path, encoding="utf-8") as f:
        con.executescript(f.read())


def run_queries(con, sql_path="queries.sql"):
    """Run every named query."""
    results, name, lines = {}, None, []

    with open(sql_path, encoding="utf-8") as f:
        content = f.read()

    for line in content.splitlines() + ["-- name: END"]:
        if line.strip().lower().startswith("-- name:"):
            if name and "".join(lines).strip():
                cur = con.execute("\n".join(lines))
                results[name] = (
                    [d[0] for d in cur.description],
                    cur.fetchall()
                )
            name, lines = line.split(":", 1)[1].strip(), []
        else:
            lines.append(line)

    return results


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def clean_register(csv_path):
    """Clean purchase register according to L1-L7."""
    rows = read_csv(csv_path)
    cleaned = []
    seen = set()

    for original in rows:
        row = {
            key: (value or "").strip()
            for key, value in original.items()
        }

        row["store_code"] = row["store_code"].upper()
        row["schedule"] = row["schedule"].upper()
        row["supplier_gstin"] = row["supplier_gstin"].upper()

        duplicate_key = (
            row["supplier_gstin"],
            row["invoice_no"],
            row["medicine_code"],
            row["batch_no"]
        )

        if duplicate_key in seen:
            continue
        seen.add(duplicate_key)

        day, month, year = row["invoice_date"].split("-")
        row["invoice_date"] = f"{year}-{month}-{day}"

        month, year = row["expiry"].split("/")
        last_day = calendar.monthrange(int(year), int(month))[1]
        row["expiry_date"] = (
            f"{year}-{month}-{last_day:02d}"
        )
        del row["expiry"]

        phones = []
        for part in row["supplier_phones"].replace(",", "/").split("/"):
            digits = "".join(ch for ch in part if ch.isdigit())
            if digits and digits not in phones:
                phones.append(digits)

        row["phones"] = phones
        del row["supplier_phones"]

        for field in ("pack_size", "gst_pct", "mrp", "qty", "rate"):
            row[field] = int(row[field])

        cleaned.append(row)

    return cleaned


def load_stores_customers(con, data_dir="data"):
    """Load stores and customers."""
    for index, row in enumerate(read_csv(
        os.path.join(data_dir, "stores.csv")
    ), start=1):
        con.execute(
            """INSERT INTO stores
               (store_id, code, city, opened_on)
               VALUES (?, ?, ?, ?)""",
            (
                index,
                row["store_code"],
                row["city"],
                row["opened_on"]
            )
        )

    for row in read_csv(os.path.join(data_dir, "customers.csv")):
        con.execute(
            """INSERT INTO customers
               (customer_id, name, phone, city, joined_on)
               VALUES (?, ?, ?, ?, ?)""",
            (
                int(row["customer_id"]),
                row["name"],
                row["phone"],
                row["city"],
                row["joined_on"]
            )
        )


def load_purchases(con, rows):
    """Load suppliers, medicines, batches, invoices and purchase lines."""
    supplier_ids = {}
    medicine_ids = {}
    batch_ids = {}
    invoice_ids = {}
    supplier_phones = {}

    for row in rows:
        gstin = row["supplier_gstin"]

        if gstin not in supplier_ids:
            cur = con.execute(
                """INSERT INTO suppliers (name, gstin, city)
                   VALUES (?, ?, ?)""",
                (row["supplier_name"], gstin, row["supplier_city"])
            )
            supplier_ids[gstin] = cur.lastrowid
            supplier_phones[gstin] = set()

        supplier_phones[gstin].update(row["phones"])

        code = row["medicine_code"]

        if code not in medicine_ids:
            cur = con.execute(
                """INSERT INTO medicines
                   (code, name, generic_name, schedule, pack_size, gst_pct)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    code,
                    row["medicine_name"],
                    row["generic_name"],
                    row["schedule"],
                    row["pack_size"],
                    row["gst_pct"]
                )
            )
            medicine_ids[code] = cur.lastrowid

        batch_key = (code, row["batch_no"])

        if batch_key not in batch_ids:
            cur = con.execute(
                """INSERT INTO batches
                   (medicine_id, batch_no, expiry_date, mrp)
                   VALUES (?, ?, ?, ?)""",
                (
                    medicine_ids[code],
                    row["batch_no"],
                    row["expiry_date"],
                    row["mrp"]
                )
            )
            batch_ids[batch_key] = cur.lastrowid

        invoice_key = (gstin, row["invoice_no"])

        if invoice_key not in invoice_ids:
            cur = con.execute(
                """INSERT INTO purchase_invoices
                   (supplier_id, store_id, invoice_no, invoice_date)
                   VALUES (
                       ?,
                       (SELECT store_id FROM stores WHERE code = ?),
                       ?,
                       ?
                   )""",
                (
                    supplier_ids[gstin],
                    row["store_code"],
                    row["invoice_no"],
                    row["invoice_date"]
                )
            )
            invoice_ids[invoice_key] = cur.lastrowid

        con.execute(
            """INSERT INTO purchase_lines
               (invoice_id, batch_id, qty, rate)
               VALUES (?, ?, ?, ?)""",
            (
                invoice_ids[invoice_key],
                batch_ids[batch_key],
                row["qty"],
                row["rate"]
            )
        )

    for gstin, phones in supplier_phones.items():
        for phone in sorted(phones):
            con.execute(
                """INSERT INTO supplier_phones
                   (supplier_id, phone) VALUES (?, ?)""",
                (supplier_ids[gstin], phone)
            )



def load_sales(con, data_dir="data"):
    """Load bills and bill items."""

    # Map store code to store ID
    store_ids = {
        row[0]: row[1]
        for row in con.execute(
            "SELECT code, store_id FROM stores"
        ).fetchall()
    }

    # Load bills
    for row in read_csv(os.path.join(data_dir, "bills.csv")):
        customer_id = row.get("customer_id", "").strip()
        prescription_ref = row.get("prescription_ref", "").strip()

        store_code = row["store_code"].strip().upper()

        if store_code not in store_ids:
            raise ValueError(f"Unknown store code: {store_code}")

        con.execute(
            """
            INSERT INTO bills
            (bill_id, store_id, customer_id, bill_time,
             payment, prescription_ref)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                int(row["bill_id"]),
                store_ids[store_code],
                int(customer_id) if customer_id else None,
                row["bill_time"],
                row["payment"].strip().upper(),
                prescription_ref or None
            )
        )

    # Temporary table for bill items
    con.execute("""
        CREATE TEMP TABLE temp_bill_items (
            bill_id INTEGER,
            medicine_code TEXT,
            batch_no TEXT,
            qty INTEGER,
            unit_price INTEGER
        )
    """)

    item_rows = read_csv(os.path.join(data_dir, "bill_items.csv"))

    con.executemany(
        """
        INSERT INTO temp_bill_items
        (bill_id, medicine_code, batch_no, qty, unit_price)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (
                int(row["bill_id"]),
                row["medicine_code"].strip(),
                row["batch_no"].strip(),
                int(row["qty"]),
                int(row["unit_price"])
            )
            for row in item_rows
        ]
    )

    # Insert bill items using medicine and batch mapping
    con.execute("""
        INSERT INTO bill_items (bill_id, batch_id, qty, unit_price)
        SELECT
            t.bill_id,
            b.batch_id,
            t.qty,
            t.unit_price
        FROM temp_bill_items t
        JOIN medicines m
          ON m.code = t.medicine_code
        JOIN batches b
          ON b.medicine_id = m.medicine_id
         AND b.batch_no = t.batch_no
    """)

    con.execute("DROP TABLE temp_bill_items")



def build_stock(con):
    """Calculate remaining stock for each purchased store/batch."""
    con.execute("""
        INSERT INTO stock (store_id, batch_id, qty)
        SELECT
            p.store_id,
            pl.batch_id,
            SUM(pl.qty) - COALESCE((
                SELECT SUM(bi.qty)
                FROM bill_items bi
                JOIN bills b ON b.bill_id = bi.bill_id
                WHERE b.store_id = p.store_id
                  AND bi.batch_id = pl.batch_id
            ), 0)
        FROM purchase_invoices p
        JOIN purchase_lines pl ON pl.invoice_id = p.invoice_id
        GROUP BY p.store_id, pl.batch_id
    """)


def table_counts(con):
    """Return row counts for all 12 tables."""
    return {
        table: con.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]
        for table in TABLES
    }



def build_db(db_path, data_dir="data"):
    """Build a fresh database."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    schema_path = os.path.join(base_dir, "schema.sql")
    data_path = os.path.join(base_dir, data_dir)

    if os.path.exists(db_path):
        os.remove(db_path)

    con = connect(db_path)

    try:
        # Create all database tables
        run_script(con, schema_path)
        
        # Verify required tables exist
        existing = {
            row[0] for row in con.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }

        missing = set(TABLES) - existing
        if missing:
            raise RuntimeError(
                f"Missing tables after schema creation: {sorted(missing)}"
            )

        con.execute("BEGIN")

        rows = clean_register(
            os.path.join(data_path, "purchase_register.csv")
        )

        load_stores_customers(con, data_path)
        load_purchases(con, rows)
        load_sales(con, data_path)
        build_stock(con)
        con.execute("COMMIT")
        
        logic_path = os.path.join(base_dir, "logic.sql")
        run_script(con, logic_path)
        
        return con

    except Exception:
        if con.in_transaction:
            con.execute("ROLLBACK")
        con.close()
        raise



def main(argv=None):
    argv = argv or sys.argv[1:]
    db_path = argv[0] if argv else "mullai.db"

    con = build_db(db_path)

    try:
        counts = table_counts(con)

        for table in TABLES:
            print(f"{table}: {counts[table]}")

        units = con.execute(
            "SELECT COALESCE(SUM(qty), 0) FROM stock"
        ).fetchone()[0]

        print(f"Units in stock: {units}")

    finally:
        con.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
