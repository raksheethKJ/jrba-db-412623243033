
# reports.py - Mullai Medicals report helpers
import calendar


def find_customers(con, name_part):
    """Customers whose name contains name_part (any case).
    Returns a list of (customer_id, name, phone), sorted by customer_id."""
    sql = """
        SELECT customer_id, name, phone
        FROM customers
        WHERE name LIKE ?
        ORDER BY customer_id
    """
    return con.execute(sql, (f"%{name_part}%",)).fetchall()


def month_revenue(con, store_code, month):
    """Revenue of one store in one month (YYYY-MM), including the last day."""
    y, m = (int(x) for x in month.split("-"))

    first = f"{y:04d}-{m:02d}-01"

    if m == 12:
        next_month = f"{y + 1:04d}-01-01"
    else:
        next_month = f"{y:04d}-{m + 1:02d}-01"

    sql = """
        SELECT COALESCE(SUM(i.qty * i.unit_price), 0)
        FROM bills b
        JOIN stores s ON s.store_id = b.store_id
        JOIN bill_items i ON i.bill_id = b.bill_id
        WHERE s.code = ?
          AND b.bill_time >= ?
          AND b.bill_time < ?
    """
    return con.execute(sql, (store_code, first, next_month)).fetchone()[0]


def walk_in_bills(con, store_code):
    """Number of bills at a store that have no customer."""
    sql = """
        SELECT COUNT(*)
        FROM bills b
        JOIN stores s ON s.store_id = b.store_id
        WHERE s.code = ?
          AND b.customer_id IS NULL
    """
    return con.execute(sql, (store_code,)).fetchone()[0]


def avg_units_per_bill(con, store_code):
    """Average number of units per bill, rounded to 2 decimals."""
    sql = """
        SELECT COALESCE(
            ROUND(1.0 * SUM(i.qty) / COUNT(DISTINCT b.bill_id), 2),
            0
        )
        FROM bills b
        JOIN stores s ON s.store_id = b.store_id
        LEFT JOIN bill_items i ON i.bill_id = b.bill_id
        WHERE s.code = ?
    """
    return con.execute(sql, (store_code,)).fetchone()[0]


def customer_visits(con, city):
    """Every customer of a city, including customers with zero visits."""
    sql = """
        SELECT
            c.customer_id,
            c.name,
            COUNT(b.bill_id) AS visits
        FROM customers c
        LEFT JOIN bills b ON b.customer_id = c.customer_id
        WHERE c.city = ?
        GROUP BY c.customer_id, c.name
        ORDER BY visits DESC, c.customer_id
    """
    return con.execute(sql, (city,)).fetchall()


def store_bill_stats(con):
    """Bill count and revenue for every store, sorted by store code."""
    sql = """
        SELECT
            s.code,
            COUNT(DISTINCT b.bill_id) AS bills,
            COALESCE(SUM(i.qty * i.unit_price), 0) AS revenue
        FROM stores s
        LEFT JOIN bills b ON b.store_id = s.store_id
        LEFT JOIN bill_items i ON i.bill_id = b.bill_id
        GROUP BY s.store_id, s.code
        ORDER BY s.code
    """
    return con.execute(sql).fetchall()
