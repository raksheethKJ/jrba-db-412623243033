
# perf.py - Mullai Medicals performance helpers

import statistics
import time


def query_plan(con, sql, params=()):
    """Return SQLite query execution plan."""
    return con.execute(
        "EXPLAIN QUERY PLAN " + sql,
        params
    ).fetchall()


def time_query(con, sql, params=(), runs=7):
    """Return median query execution time in milliseconds."""
    timings = []

    for _ in range(runs):
        start = time.perf_counter()
        con.execute(sql, params).fetchall()
        end = time.perf_counter()

        timings.append((end - start) * 1000)

    return round(statistics.median(timings), 3)


def apply_indexes(con, indexes_path="indexes.sql"):
    """Apply indexes and refresh SQLite statistics."""
    with open(indexes_path, encoding="utf-8") as f:
        con.executescript(f.read())

    con.execute("ANALYZE")
