
-- Task 3: Views and Triggers
-- Mullai Medicals Database

PRAGMA foreign_keys = ON;

-- =========================================
-- VIEW 1: Bill totals
-- =========================================
DROP VIEW IF EXISTS v_bill_totals;

CREATE VIEW v_bill_totals AS
SELECT
    b.bill_id,
    s.code AS store_code,
    date(b.bill_time) AS bill_date,
    b.customer_id,
    COUNT(bi.bill_id) AS lines,
    COALESCE(SUM(bi.qty), 0) AS units,
    COALESCE(SUM(bi.qty * bi.unit_price), 0) AS amount
FROM bills b
JOIN stores s ON s.store_id = b.store_id
LEFT JOIN bill_items bi ON bi.bill_id = b.bill_id
GROUP BY
    b.bill_id,
    s.code,
    date(b.bill_time),
    b.customer_id;


-- =========================================
-- VIEW 2: Stock status
-- =========================================
DROP VIEW IF EXISTS v_stock_status;

CREATE VIEW v_stock_status AS
SELECT
    st.code AS store_code,
    m.code AS medicine_code,
    m.name AS medicine_name,
    SUM(CASE WHEN sk.qty > 0 THEN 1 ELSE 0 END) AS batches,
    SUM(sk.qty) AS qty,
    MIN(
        CASE WHEN sk.qty > 0 THEN ba.expiry_date END
    ) AS nearest_expiry,
    CASE
        WHEN SUM(sk.qty) = 0 THEN 'OUT'
        WHEN SUM(sk.qty) < 40 THEN 'LOW'
        ELSE 'OK'
    END AS status
FROM stock sk
JOIN stores st ON st.store_id = sk.store_id
JOIN batches ba ON ba.batch_id = sk.batch_id
JOIN medicines m ON m.medicine_id = ba.medicine_id
GROUP BY st.store_id, m.medicine_id;


-- =========================================
-- TRIGGER 1: Prescription required
-- =========================================
DROP TRIGGER IF EXISTS trg_bill_items_rx;

CREATE TRIGGER trg_bill_items_rx
BEFORE INSERT ON bill_items
BEGIN
    SELECT RAISE(ABORT, 'Prescription required')
    WHERE EXISTS (
        SELECT 1
        FROM batches ba
        JOIN medicines m ON m.medicine_id = ba.medicine_id
        JOIN bills b ON b.bill_id = NEW.bill_id
        WHERE ba.batch_id = NEW.batch_id
          AND m.schedule IN ('H', 'H1')
          AND b.prescription_ref IS NULL
    );
END;


-- =========================================
-- TRIGGER 2: Expired batch protection
-- =========================================
DROP TRIGGER IF EXISTS trg_bill_items_expiry;

CREATE TRIGGER trg_bill_items_expiry
BEFORE INSERT ON bill_items
BEGIN
    SELECT RAISE(ABORT, 'Expired batch')
    WHERE EXISTS (
        SELECT 1
        FROM batches ba
        JOIN bills b ON b.bill_id = NEW.bill_id
        WHERE ba.batch_id = NEW.batch_id
          AND ba.expiry_date < date(b.bill_time)
    );
END;


-- =========================================
-- TRIGGER 3: Stock availability
-- =========================================
DROP TRIGGER IF EXISTS trg_bill_items_stock;

CREATE TRIGGER trg_bill_items_stock
BEFORE INSERT ON bill_items
BEGIN
    SELECT RAISE(ABORT, 'Not enough stock')
    WHERE NOT EXISTS (
        SELECT 1
        FROM bills b
        JOIN stock sk
          ON sk.store_id = b.store_id
         AND sk.batch_id = NEW.batch_id
        WHERE b.bill_id = NEW.bill_id
          AND sk.qty >= NEW.qty
    );
END;


-- =========================================
-- TRIGGER 4: Reduce stock and record H1 sales
-- =========================================
DROP TRIGGER IF EXISTS trg_bill_items_after;

CREATE TRIGGER trg_bill_items_after
AFTER INSERT ON bill_items
BEGIN
    UPDATE stock
    SET qty = qty - NEW.qty
    WHERE batch_id = NEW.batch_id
      AND store_id = (
          SELECT store_id
          FROM bills
          WHERE bill_id = NEW.bill_id
      );

    INSERT INTO h1_register (
        bill_id,
        batch_id,
        qty,
        prescription_ref,
        logged_at
    )
    SELECT
        b.bill_id,
        NEW.batch_id,
        NEW.qty,
        b.prescription_ref,
        b.bill_time
    FROM bills b
    JOIN batches ba ON ba.batch_id = NEW.batch_id
    JOIN medicines m ON m.medicine_id = ba.medicine_id
    WHERE b.bill_id = NEW.bill_id
      AND m.schedule = 'H1';
END;
