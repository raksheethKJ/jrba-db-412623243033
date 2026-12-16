
import sqlite3


class BillingError(Exception):
    """Raised when a bill cannot be completed safely."""
    pass


def create_bill(
    con,
    store_code,
    items,
    bill_time,
    payment="CASH",
    customer_phone=None,
    prescription_ref=None
):
    """Create one complete bill using FEFO batch allocation."""

    try:
        con.execute("BEGIN IMMEDIATE")

        store = con.execute(
            "SELECT store_id FROM stores WHERE code = ?",
            (store_code.upper(),)
        ).fetchone()

        if not store:
            raise BillingError(f"Unknown store: {store_code}")

        store_id = store[0]
        customer_id = None

        if customer_phone:
            customer = con.execute(
                "SELECT customer_id FROM customers WHERE phone = ?",
                (customer_phone,)
            ).fetchone()

            if not customer:
                raise BillingError("Unknown customer")

            customer_id = customer[0]

        if not items:
            raise BillingError("No items in bill")

        cur = con.execute(
            """
            INSERT INTO bills
                (store_id, customer_id, bill_time, payment, prescription_ref)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                store_id,
                customer_id,
                bill_time,
                payment.upper(),
                prescription_ref
            )
        )

        bill_id = cur.lastrowid

        for medicine_code, quantity in items:
            if not isinstance(quantity, int) or quantity <= 0:
                raise BillingError(
                    f"Invalid quantity for {medicine_code}"
                )

            batches = con.execute(
                """
                SELECT
                    b.batch_id,
                    b.mrp,
                    st.qty
                FROM batches b
                JOIN medicines m
                    ON m.medicine_id = b.medicine_id
                JOIN stock st
                    ON st.batch_id = b.batch_id
                WHERE st.store_id = ?
                  AND m.code = ?
                  AND st.qty > 0
                  AND b.expiry_date >= date(?)
                ORDER BY b.expiry_date ASC, b.batch_id ASC
                """,
                (store_id, medicine_code.upper(), bill_time)
            ).fetchall()

            available = sum(row[2] for row in batches)

            if available < quantity:
                raise BillingError(
                    f"Not enough stock: {medicine_code}"
                )

            remaining = quantity

            for batch_id, mrp, stock_qty in batches:
                if remaining == 0:
                    break

                take = min(remaining, stock_qty)

                con.execute(
                    """
                    INSERT INTO bill_items
                        (bill_id, batch_id, qty, unit_price)
                    VALUES (?, ?, ?, ?)
                    """,
                    (bill_id, batch_id, take, mrp)
                )

                # The AFTER INSERT trigger reduces stock.
                remaining -= take

        con.execute("COMMIT")
        return bill_id

    except sqlite3.IntegrityError as exc:
        if con.in_transaction:
            con.execute("ROLLBACK")
        raise BillingError(str(exc)) from exc

    except Exception:
        if con.in_transaction:
            con.execute("ROLLBACK")
        raise


def _prepare_demo_stock(db_path):
    con = sqlite3.connect(db_path)
    con.execute("""
        CREATE TABLE IF NOT EXISTS demo_stock (
            item TEXT PRIMARY KEY,
            qty INTEGER NOT NULL CHECK (qty >= 0)
        )
    """)
    con.execute(
        "INSERT OR REPLACE INTO demo_stock(item, qty) VALUES ('PCM500', 5)"
    )
    con.commit()
    con.close()


def lost_update_demo(db_path):
    """Show the unsafe and safe ways of updating shared stock."""

    _prepare_demo_stock(db_path)

    a = sqlite3.connect(db_path, isolation_level=None)
    b = sqlite3.connect(db_path, isolation_level=None)

    # Naive approach: both counters read the same quantity.
    qty_a = a.execute(
        "SELECT qty FROM demo_stock WHERE item='PCM500'"
    ).fetchone()[0]

    qty_b = b.execute(
        "SELECT qty FROM demo_stock WHERE item='PCM500'"
    ).fetchone()[0]

    naive_units_sold = 0

    if qty_a >= 3:
        a.execute(
            "UPDATE demo_stock SET qty=? WHERE item='PCM500'",
            (qty_a - 3,)
        )
        naive_units_sold += 3

    if qty_b >= 3:
        b.execute(
            "UPDATE demo_stock SET qty=? WHERE item='PCM500'",
            (qty_b - 3,)
        )
        naive_units_sold += 3

    naive_final = a.execute(
        "SELECT qty FROM demo_stock WHERE item='PCM500'"
    ).fetchone()[0]

    # Safe approach: one atomic UPDATE with a stock condition.
    a.execute(
        "UPDATE demo_stock SET qty=5 WHERE item='PCM500'"
    )

    safe_units_sold = 0

    for connection in (a, b):
        cur = connection.execute(
            """
            UPDATE demo_stock
            SET qty = qty - 3
            WHERE item = 'PCM500' AND qty >= 3
            """
        )

        if cur.rowcount == 1:
            safe_units_sold += 3

    safe_final = a.execute(
        "SELECT qty FROM demo_stock WHERE item='PCM500'"
    ).fetchone()[0]

    a.close()
    b.close()

    return {
        "naive_final": naive_final,
        "naive_units_sold": naive_units_sold,
        "safe_final": safe_final,
        "safe_units_sold": safe_units_sold
    }



def dirty_read_demo(db_path):
    """Show that another connection cannot read uncommitted data."""

    _prepare_demo_stock(db_path)

    a = sqlite3.connect(db_path, isolation_level=None)
    b = sqlite3.connect(db_path, isolation_level=None)

    try:
        b.execute("PRAGMA read_uncommitted = OFF")

        a.execute("BEGIN")
        a.execute(
            "UPDATE demo_stock SET qty=0 WHERE item='PCM500'"
        )

        before_commit = b.execute(
            "SELECT qty FROM demo_stock WHERE item='PCM500'"
        ).fetchone()[0]

        a.execute("COMMIT")

        after_commit = b.execute(
            "SELECT qty FROM demo_stock WHERE item='PCM500'"
        ).fetchone()[0]

        return {
            "before_commit": before_commit,
            "after_commit": after_commit
        }

    finally:
        if a.in_transaction:
            a.execute("ROLLBACK")
        a.close()
        b.close()
