
# BUGS.md - Mullai Medicals

## Six bugs identified and fixed in reports.py

### 1. SQL Injection
- Problem: Customer search used an f-string to construct SQL.
- Fix: Used parameterized SQL with LIKE ?.

### 2. Monthly Revenue Date Filtering
- Problem: BETWEEN with date-only values could exclude bills later on the final day.
- Fix: Used an inclusive start and exclusive next-month boundary.

### 3. Walk-in Bill Count
- Problem: Compared customer_id with NULL using = NULL.
- Fix: Used IS NULL.

### 4. Average Units Per Bill
- Problem: Integer division could produce inaccurate averages, and bills without items were excluded.
- Fix: Used floating-point division and LEFT JOIN.

### 5. Customer Visits
- Problem: COUNT(*) incorrectly counted customers with no bills as having one visit.
- Fix: Used COUNT(b.bill_id) with LEFT JOIN.

### 6. Store Bill Statistics
- Problem: INNER JOIN excluded stores without bills and could inflate bill counts.
- Fix: Used LEFT JOIN and COUNT(DISTINCT b.bill_id).
