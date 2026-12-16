
```mermaid
erDiagram
    STORES ||--o{ PURCHASE_INVOICES : receives
    SUPPLIERS ||--o{ PURCHASE_INVOICES : supplies
    SUPPLIERS ||--o{ SUPPLIER_PHONES : has
    MEDICINES ||--o{ BATCHES : contains
    PURCHASE_INVOICES ||--o{ PURCHASE_LINES : includes
    BATCHES ||--o{ PURCHASE_LINES : purchased_as
    STORES ||--o{ STOCK : holds
    BATCHES ||--o{ STOCK : stored_as
    STORES ||--o{ BILLS : creates
    CUSTOMERS o|--o{ BILLS : owns
    BILLS ||--o{ BILL_ITEMS : contains
    BATCHES ||--o{ BILL_ITEMS : sold_as
    BILLS ||--o{ H1_REGISTER : recorded_in
    BATCHES ||--o{ H1_REGISTER : registered

    STORES {
        int store_id PK
        string code
        string city
        string opened_on
    }
    SUPPLIERS {
        int supplier_id PK
        string name
        string gstin
        string city
    }
    SUPPLIER_PHONES {
        int supplier_id PK, FK
        string phone PK
    }
    MEDICINES {
        int medicine_id PK
        string code
        string name
        string generic_name
        string schedule
        int pack_size
        int gst_pct
    }
    BATCHES {
        int batch_id PK
        int medicine_id FK
        string batch_no
        string expiry_date
        int mrp
    }
    PURCHASE_INVOICES {
        int invoice_id PK
        int supplier_id FK
        int store_id FK
        string invoice_no
        string invoice_date
    }
    PURCHASE_LINES {
        int invoice_id PK, FK
        int batch_id PK, FK
        int qty
        int rate
    }
    STOCK {
        int store_id PK, FK
        int batch_id PK, FK
        int qty
    }
    CUSTOMERS {
        int customer_id PK
        string name
        string phone
        string city
        string joined_on
    }
    BILLS {
        int bill_id PK
        int store_id FK
        int customer_id FK
        string bill_time
        string payment
        string prescription_ref
    }
    BILL_ITEMS {
        int bill_id PK, FK
        int batch_id PK, FK
        int qty
        int unit_price
    }
    H1_REGISTER {
        int entry_id PK
        int bill_id FK
        int batch_id FK
        int qty
        string prescription_ref
        string logged_at
    }
```
