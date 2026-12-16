# jrba-db-412623243033
JRBA Database / SQL Developer Project

# Mullai Medicals Database Management System

A Python and SQLite-based database project for managing a multi-store medical business.

## Project Overview

This project manages medical stores, suppliers, medicines, batches, purchases, inventory, customers, billing, and Schedule H1 records.

## Technologies Used

- Python 3.13
- SQLite
- SQL
- Git and GitHub
- Pytest
- GitHub Actions

## Database Design

The database contains 12 related tables:

1. Stores
2. Suppliers
3. Supplier Phones
4. Medicines
5. Batches
6. Purchase Invoices
7. Purchase Lines
8. Stock
9. Customers
10. Bills
11. Bill Items
12. H1 Register

See [ER Diagram](ER_DIAGRAM.md) for the database relationships.

## Main Features

- Database schema and sample data loading
- Eight business SQL queries
- Views and triggers
- FEFO-based medicine billing
- Expiry and prescription validation
- Inventory updates
- Business reports
- Query performance optimization
- Automated testing

## How to Run

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the automated tests:

```bash
python -m pytest -v
```

## Testing

All 20 automated tests passed locally. GitHub Actions was also used to verify the project.

## Project Documentation

- [Project Report](PROJECT_REPORT.md)
- [AI Usage Log](AI_Usage_Log.md)
- [ER Diagram](ER_DIAGRAM.md)
- [Bug Analysis](BUGS.md)

## Author

**Raksheeth KJ**
