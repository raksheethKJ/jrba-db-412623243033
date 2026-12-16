
-- name: store_summary
SELECT
    s.code,
    s.city,
    COUNT(DISTINCT b.bill_id) AS bills,
    COALESCE(SUM(bi.qty * bi.unit_price), 0) AS revenue,
    ROUND(
        COALESCE(SUM(bi.qty * bi.unit_price), 0) * 1.0 /
        NULLIF(COUNT(DISTINCT b.bill_id), 0), 2
    ) AS avg_bill,
    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN b.customer_id IS NULL THEN b.bill_id
        END) / NULLIF(COUNT(DISTINCT b.bill_id), 0), 1
    ) AS walk_in_pct
FROM stores s
LEFT JOIN bills b ON b.store_id = s.store_id
LEFT JOIN bill_items bi ON bi.bill_id = b.bill_id
GROUP BY s.store_id
ORDER BY s.code;


-- name: monthly_growth
WITH monthly AS (
    SELECT
        strftime('%Y-%m', b.bill_time) AS month,
        SUM(bi.qty * bi.unit_price) AS revenue
    FROM bills b
    JOIN bill_items bi ON bi.bill_id = b.bill_id
    WHERE date(b.bill_time) <= '2026-03-31'
    GROUP BY strftime('%Y-%m', b.bill_time)
),
growth AS (
    SELECT
        month,
        revenue,
        LAG(revenue) OVER (ORDER BY month) AS prev_revenue
    FROM monthly
)
SELECT
    month,
    revenue,
    prev_revenue,
    CASE
        WHEN prev_revenue IS NULL OR prev_revenue = 0 THEN NULL
        ELSE ROUND(
            100.0 * (revenue - prev_revenue) / prev_revenue, 1
        )
    END AS growth_pct
FROM growth
ORDER BY month;


-- name: top3_medicines_by_store
WITH medicine_sales AS (
    SELECT
        s.code AS store_code,
        m.name AS medicine,
        SUM(bi.qty) AS units,
        SUM(bi.qty * bi.unit_price) AS revenue
    FROM stores s
    JOIN bills b ON b.store_id = s.store_id
    JOIN bill_items bi ON bi.bill_id = b.bill_id
    JOIN batches ba ON ba.batch_id = bi.batch_id
    JOIN medicines m ON m.medicine_id = ba.medicine_id
    GROUP BY s.code, m.medicine_id
),
ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY store_code
            ORDER BY revenue DESC, medicine ASC
        ) AS rank
    FROM medicine_sales
)
SELECT store_code, rank, medicine, units, revenue
FROM ranked
WHERE rank <= 3
ORDER BY store_code, rank;


-- name: salem_march_running_total
WITH daily AS (
    SELECT
        date(b.bill_time) AS day,
        SUM(bi.qty * bi.unit_price) AS revenue
    FROM bills b
    JOIN bill_items bi ON bi.bill_id = b.bill_id
    JOIN stores s ON s.store_id = b.store_id
    WHERE s.code = 'SLM'
      AND date(b.bill_time) BETWEEN '2026-03-01' AND '2026-03-31'
    GROUP BY date(b.bill_time)
)
SELECT
    day,
    revenue,
    SUM(revenue) OVER (ORDER BY day) AS running_revenue
FROM daily
ORDER BY day;



-- name: customer_tiers
WITH customer_spend AS (
    SELECT
        c.customer_id,
        COALESCE(SUM(bi.qty * bi.unit_price), 0) AS revenue
    FROM customers c
    LEFT JOIN bills b ON b.customer_id = c.customer_id
    LEFT JOIN bill_items bi ON bi.bill_id = b.bill_id
    GROUP BY c.customer_id
),
tiered AS (
    SELECT
        CASE
            WHEN revenue >= 10000 THEN 'Gold'
            WHEN revenue >= 3000 THEN 'Silver'
            WHEN revenue > 0 THEN 'Bronze'
            ELSE 'Inactive'
        END AS tier,
        revenue
    FROM customer_spend
)
SELECT
    tier,
    COUNT(*) AS customers,
    SUM(revenue) AS revenue
FROM tiered
GROUP BY tier
ORDER BY CASE tier
    WHEN 'Gold' THEN 1
    WHEN 'Silver' THEN 2
    WHEN 'Bronze' THEN 3
    ELSE 4
END;



-- name: expiry_risk
SELECT
    s.code AS store_code,
    m.code AS medicine_code,
    ba.batch_no,
    ba.expiry_date,
    st.qty,
    st.qty * ba.mrp AS value_at_mrp,
    CASE
        WHEN ba.expiry_date < '2026-03-31' THEN 'EXPIRED'
        ELSE 'NEAR'
    END AS status
FROM stock st
JOIN stores s ON s.store_id = st.store_id
JOIN batches ba ON ba.batch_id = st.batch_id
JOIN medicines m ON m.medicine_id = ba.medicine_id
WHERE st.qty > 0
  AND ba.expiry_date <= date('2026-03-31', '+90 days')
ORDER BY ba.expiry_date, s.code, m.code;


-- name: slow_movers
SELECT
    m.code,
    m.name,
    COALESCE(SUM(st.qty), 0) AS stock_qty,
    (
        SELECT MAX(date(b.bill_time))
        FROM bill_items bi
        JOIN bills b ON b.bill_id = bi.bill_id
        JOIN batches ba ON ba.batch_id = bi.batch_id
        WHERE ba.medicine_id = m.medicine_id
    ) AS last_sold
FROM medicines m
LEFT JOIN batches ba ON ba.medicine_id = m.medicine_id
LEFT JOIN stock st ON st.batch_id = ba.batch_id
GROUP BY m.medicine_id
HAVING NOT EXISTS (
    SELECT 1
    FROM bill_items bi
    JOIN batches b ON b.batch_id = bi.batch_id
    JOIN bills bill ON bill.bill_id = bi.bill_id
    WHERE b.medicine_id = m.medicine_id
      AND date(bill.bill_time) >= '2026-02-01'
)
ORDER BY m.code;


-- name: supplier_share
WITH supplier_totals AS (
    SELECT
        s.name AS supplier,
        COUNT(DISTINCT pi.invoice_id) AS invoices,
        SUM(pl.qty * pl.rate) AS purchase_value
    FROM suppliers s
    JOIN purchase_invoices pi
        ON pi.supplier_id = s.supplier_id
    JOIN purchase_lines pl
        ON pl.invoice_id = pi.invoice_id
    GROUP BY s.supplier_id
)
SELECT
    supplier,
    invoices,
    purchase_value,
    ROUND(
        100.0 * purchase_value /
        SUM(purchase_value) OVER (), 1
    ) AS share_pct
FROM supplier_totals
ORDER BY purchase_value DESC;
