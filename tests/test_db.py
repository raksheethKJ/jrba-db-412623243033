
import sqlite3
from pathlib import Path

import pytest

from db import build_db, TABLES, run_queries
from billing import create_bill, BillingError
import reports
from perf import query_plan, apply_indexes


@pytest.fixture(scope="module")
def con(tmp_path_factory):
    """Create one fresh test database for this test module."""
    db_path = tmp_path_factory.mktemp("database") / "test.db"
    connection = build_db(str(db_path))
    yield connection
    connection.close()


# 1. Check all required tables
def test_all_tables_exist(con):
    actual = {
        row[0] for row in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }
    assert set(TABLES).issubset(actual)


# 2. Check medicine data
def test_medicines_loaded(con):
    count = con.execute("SELECT COUNT(*) FROM medicines").fetchone()[0]
    assert count == 31


# 3. Check store data
def test_stores_loaded(con):
    count = con.execute("SELECT COUNT(*) FROM stores").fetchone()[0]
    assert count == 4


# 4. Check foreign keys
def test_foreign_keys_enabled(con):
    assert con.execute("PRAGMA foreign_keys").fetchone()[0] == 1


# 5. Check required views
def test_views_exist(con):
    views = {
        row[0] for row in con.execute(
            "SELECT name FROM sqlite_master WHERE type='view'"
        )
    }
    assert {"v_bill_totals", "v_stock_status"}.issubset(views)


# 6. Check required triggers
def test_triggers_exist(con):
    triggers = {
        row[0] for row in con.execute(
            "SELECT name FROM sqlite_master WHERE type='trigger'"
        )
    }
    assert len({
        "trg_bill_items_rx",
        "trg_bill_items_expiry",
        "trg_bill_items_stock",
        "trg_bill_items_after"
    } - triggers) == 0


# 7. Check SQL report queries
def test_all_report_queries_run(con):
    results = run_queries(con)
    assert len(results) == 8


# 8. Check store summary
def test_store_summary(con):
    results = run_queries(con)
    assert len(results["store_summary"][1]) == 4


# 9. Check expired batch report
def test_expiry_risk_report(con):
    results = run_queries(con)
    rows = results["expiry_risk"][1]
    assert any(row[2] == "ZN25068" for row in rows)


# 10. Check safe customer search
def test_customer_search(con):
    results = reports.find_customers(con, "ar")
    assert isinstance(results, list)
    assert all(len(row) == 3 for row in results)


# 11. Check SQL injection protection
def test_customer_search_safe(con):
    results = reports.find_customers(con, "' OR 1=1 --")
    assert results == []


# 12. Check monthly revenue
def test_month_revenue(con):
    revenue = reports.month_revenue(con, "SLM", "2026-03")
    assert revenue == 344505


# 13. Check walk-in bills
def test_walk_in_bills(con):
    result = reports.walk_in_bills(con, "SLM")
    assert result == 5684


# 14. Check average units
def test_average_units(con):
    result = reports.avg_units_per_bill(con, "SLM")
    assert result == 4.62


# 15. Check customer visits
def test_customer_visits(con):
    result = reports.customer_visits(con, "Avadi")
    assert result == []


# 16. Check store statistics
def test_store_statistics(con):
    result = reports.store_bill_stats(con)
    assert len(result) == 4
    assert [row[0] for row in result] == ["DPI", "KGI", "NMK", "SLM"]


# 17. Check FEFO billing
def test_fefo_billing(con):
    bill_id = create_bill(
        con,
        "SLM",
        [("PCM500", 10)],
        "2026-04-01 10:00"
    )

    rows = con.execute("""
        SELECT b.batch_no, bi.qty
        FROM bill_items bi
        JOIN batches b ON b.batch_id = bi.batch_id
        WHERE bi.bill_id = ?
        ORDER BY b.expiry_date, b.batch_id
    """, (bill_id,)).fetchall()

    assert rows == [
        ("PC25031", 4),
        ("PC26023", 6)
    ]


# 18. Check expiry trigger
def test_expired_batch_rejected(con):
    bill_id = con.execute("""
        INSERT INTO bills (store_id, bill_time, payment)
        SELECT store_id, '2026-04-01 10:00', 'CASH'
        FROM stores WHERE code = 'SLM'
    """).lastrowid

    batch_id = con.execute("""
        SELECT batch_id FROM batches
        WHERE batch_no = 'ZN25068'
    """).fetchone()[0]

    with pytest.raises(sqlite3.IntegrityError, match="Expired batch"):
        con.execute("""
            INSERT INTO bill_items
                (bill_id, batch_id, qty, unit_price)
            VALUES (?, ?, 1, 20)
        """, (bill_id, batch_id))


# 19. Check performance indexes
def test_performance_indexes(con):
    root = Path(__file__).resolve().parents[1]
    apply_indexes(con, str(root / "indexes.sql"))

    indexes = {
        row[0] for row in con.execute(
            "SELECT name FROM sqlite_master WHERE type='index'"
        )
    }

    required = {
        "idx_bills_customer_time",
        "idx_batches_medicine",
        "idx_bill_items_batch",
        "idx_bills_time"
    }

    assert required.issubset(indexes)


# 20. Check optimized query plan
def test_optimized_query_plan(con):
    sql = """
        SELECT bill_id, bill_time
        FROM bills
        WHERE customer_id = ?
        ORDER BY bill_time
    """

    plan = query_plan(con, sql, (1,))
    details = " ".join(str(row[3]) for row in plan)

    assert "idx_bills_customer_time" in details
