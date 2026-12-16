
-- Task 1: Mullai Medicals Database Schema
-- AI-assisted (ChatGPT), checked by me.

PRAGMA foreign_keys = ON;

-- 1. Stores (B1)
CREATE TABLE stores (
    store_id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE
        CHECK (code GLOB '[A-Z][A-Z][A-Z]'), -- B1
    city TEXT NOT NULL,                     -- B1
    opened_on TEXT NOT NULL                 -- B1
);

-- 2. Suppliers (B2)
CREATE TABLE suppliers (
    supplier_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    gstin TEXT NOT NULL UNIQUE
        CHECK (length(gstin) = 15 AND gstin = upper(gstin)), -- B2
    city TEXT NOT NULL
);

-- 3. Supplier phone numbers (B3)
CREATE TABLE supplier_phones (
    supplier_id INTEGER NOT NULL,
    phone TEXT NOT NULL
        CHECK (
            length(phone) BETWEEN 10 AND 12
            AND phone NOT GLOB '*[^0-9]*'
        ), -- B3
    PRIMARY KEY (supplier_id, phone),
    FOREIGN KEY (supplier_id)
        REFERENCES suppliers(supplier_id)
        ON DELETE CASCADE -- B3
);

-- 4. Medicines (B4)
CREATE TABLE medicines (
    medicine_id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    generic_name TEXT NOT NULL,
    schedule TEXT NOT NULL
        CHECK (schedule IN ('OTC', 'H', 'H1')), -- B4
    pack_size INTEGER NOT NULL
        CHECK (pack_size > 0), -- B4
    gst_pct INTEGER NOT NULL
        CHECK (gst_pct IN (0, 5, 12, 18)) -- B4
);



CREATE TABLE batches (
    batch_id INTEGER PRIMARY KEY,
    medicine_id INTEGER NOT NULL,
    batch_no TEXT NOT NULL,
    expiry_date TEXT NOT NULL,
    mrp INTEGER NOT NULL CHECK (mrp > 0),
    UNIQUE (medicine_id, batch_no),
    FOREIGN KEY (medicine_id)
        REFERENCES medicines(medicine_id)
);

-- 6. Purchase invoices (B6)
CREATE TABLE purchase_invoices (
    invoice_id INTEGER PRIMARY KEY,
    supplier_id INTEGER NOT NULL,
    store_id INTEGER NOT NULL,
    invoice_no TEXT NOT NULL,
    invoice_date TEXT NOT NULL,
    UNIQUE (supplier_id, invoice_no),
    FOREIGN KEY (supplier_id)
        REFERENCES suppliers(supplier_id),
    FOREIGN KEY (store_id)
        REFERENCES stores(store_id)
);


-- 7. Purchase lines (B7)
CREATE TABLE purchase_lines (
    invoice_id INTEGER NOT NULL,
    batch_id INTEGER NOT NULL,
    qty INTEGER NOT NULL CHECK (qty > 0),
    rate INTEGER NOT NULL CHECK (rate > 0),
    PRIMARY KEY (invoice_id, batch_id),
    FOREIGN KEY (invoice_id)
        REFERENCES purchase_invoices(invoice_id)
        ON DELETE CASCADE,
    FOREIGN KEY (batch_id)
        REFERENCES batches(batch_id)
);

-- 8. Stock (B8)
CREATE TABLE stock (
    store_id INTEGER NOT NULL,
    batch_id INTEGER NOT NULL,
    qty INTEGER NOT NULL CHECK (qty >= 0),
    PRIMARY KEY (store_id, batch_id),
    FOREIGN KEY (store_id)
        REFERENCES stores(store_id),
    FOREIGN KEY (batch_id)
        REFERENCES batches(batch_id)
);

-- 9. Customers (B9)
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE
        CHECK (
            length(phone) = 10
            AND phone NOT GLOB '*[^0-9]*'
        ),
    city TEXT NOT NULL,
    joined_on TEXT NOT NULL
);

-- 10. Bills (B10)
CREATE TABLE bills (
    bill_id INTEGER PRIMARY KEY,
    store_id INTEGER NOT NULL,
    customer_id INTEGER,
    bill_time TEXT NOT NULL,
    payment TEXT NOT NULL
        CHECK (payment IN ('CASH', 'UPI', 'CARD')),
    prescription_ref TEXT,
    FOREIGN KEY (store_id)
        REFERENCES stores(store_id),
    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
);

-- 11. Bill items (B11)
CREATE TABLE bill_items (
    bill_id INTEGER NOT NULL,
    batch_id INTEGER NOT NULL,
    qty INTEGER NOT NULL CHECK (qty > 0),
    unit_price INTEGER NOT NULL CHECK (unit_price > 0),
    PRIMARY KEY (bill_id, batch_id),
    FOREIGN KEY (bill_id)
        REFERENCES bills(bill_id)
        ON DELETE CASCADE,
    FOREIGN KEY (batch_id)
        REFERENCES batches(batch_id)
);

-- 12. H1 register (B12)
CREATE TABLE h1_register (
    entry_id INTEGER PRIMARY KEY,
    bill_id INTEGER NOT NULL,
    batch_id INTEGER NOT NULL,
    qty INTEGER NOT NULL CHECK (qty > 0),
    prescription_ref TEXT NOT NULL,
    logged_at TEXT NOT NULL,
    FOREIGN KEY (bill_id)
        REFERENCES bills(bill_id),
    FOREIGN KEY (batch_id)
        REFERENCES batches(batch_id)
);

