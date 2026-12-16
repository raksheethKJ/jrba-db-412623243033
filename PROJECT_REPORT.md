# Mullai Medicals Database Management System – Project Report

## Project Summary

The Mullai Medicals Database Management System is a database project developed to manage medical store operations efficiently. The project focuses on organizing medicine information, supplier details, purchase records, customer information, billing and stock management across multiple stores.

The system was developed using SQLite, SQL and Python. Its main objective is to improve data organization, reduce billing errors, monitor stock levels and support business decision-making through reports.

## Database Design

The database contains 12 relational tables: stores, suppliers, supplier_phones, medicines, batches, purchase_invoices, purchase_lines, stock, customers, bills, bill_items and h1_register.

Primary keys uniquely identify records, while foreign keys maintain relationships between tables. Constraints help maintain data accuracy and consistency.

The database also uses SQL views and triggers to simplify reporting and automate important operations such as stock reduction and billing validation.

## Business Answers

Eight SQL reports were implemented to analyze medical store operations.

The reports include store-wise sales summaries, monthly revenue growth, top-three medicines by store, Salem March running revenue, customer tiers, expiry risk, slow-moving medicines and supplier purchase contribution.

The store statistics report showed the following results:

- DPI: 6,926 bills and revenue of 2,247,398.
- KGI: 5,205 bills and revenue of 1,674,831.
- NMK: 8,502 bills and revenue of 2,733,168.
- SLM: 12,783 bills and revenue of 4,103,391.

These reports help identify store performance, sales trends and inventory risks.

## Safe Billing

A Python billing module was developed with transaction management and FEFO (First Expiry First Out) batch allocation.

The system selects eligible batches based on expiry dates and allocates stock from the earliest-expiring batches first. Triggers validate prescription requirements, reject expired batches and update stock quantities.

Transactions ensure that failed billing operations are rolled back without leaving incomplete bills or incorrect stock balances.

## Bugs and Performance

Six reporting bugs were documented and fixed in BUGS.md. These included SQL injection risks, incorrect date filtering, NULL handling, integer division and inaccurate counting caused by JOIN operations.

Four database indexes were implemented to improve query performance. Query plans and execution times were compared before and after indexing. All three tested queries showed improved performance.

The automated test suite contains 20 tests, covering database structure, reports, billing, triggers and performance indexes. All 20 tests passed locally. GitHub Actions also completed successfully after the project was pushed to the repository.

## Next Improvements

Future improvements could include a graphical user interface, user authentication, role-based access, automated low-stock alerts, improved inventory forecasting and a web-based dashboard. The system could also be extended with doctor and prescription management features.

## AI Use Declaration

ChatGPT was used as an AI-assisted development tool for database design suggestions, SQL query development, Python implementation guidance, debugging, performance optimization and test preparation. The generated suggestions were reviewed, implemented and tested. The AI usage log documents the assistance received and the verification carried out during development.
