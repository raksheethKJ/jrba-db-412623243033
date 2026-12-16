# AI Usage Log – Mullai Medicals Database Project

**Project:** Mullai Medicals Database Management System  
**Student:** Raksheeth KJ  
**Technology:** Python, SQLite, SQL, GitHub Actions  
**AI Tool Used:** ChatGPT

## Entry 1 – Database Design (Task 1)

**Prompt:** Help me design a relational database schema for a medical store management system with appropriate tables, primary keys, foreign keys and constraints.

**AI Assistance:** Suggested a normalized database structure containing stores, suppliers, medicines, batches, customers, bills, bill items and related tables.

**My Verification:** Reviewed the schema, executed it in SQLite and checked that all 12 tables were created successfully.

## Entry 2 – SQL Queries (Task 2)

**Prompt:** Help me write SQL queries for store revenue, monthly growth, top-selling medicines, customer tiers, expiry risks and supplier analysis.

**AI Assistance:** Provided SQL query structures using JOIN, GROUP BY, window functions, CTEs and aggregate functions.

**My Verification:** Executed all 8 queries and checked their output.

## Entry 3 – Views and Triggers (Task 3)

**Prompt:** Help me create database views and triggers to manage billing, stock reduction, expiry validation and prescription requirements.

**AI Assistance:** Suggested SQL views and triggers for billing totals, stock status, prescription checks, expiry validation and stock updates.

**My Verification:** Tested the views and triggers using SQLite and checked their behaviour.

## Entry 4 – Safe Billing System (Task 3)

**Prompt:** Help me implement a safe Python billing function using transactions and FEFO batch allocation.

**AI Assistance:** Suggested transaction handling, validation, rollback and First Expiry First Out (FEFO) allocation logic.

**My Verification:** Tested successful billing, stock reduction, prescription rejection, expired batch rejection and rollback behaviour.

## Entry 5 – Reports and Bug Fixes (Task 4)

**Prompt:** Help me identify and fix SQL reporting problems involving customer searches, date filtering, NULL values, averages and duplicate counts.

**AI Assistance:** Suggested parameterized queries, correct date boundaries, NULL handling and improved JOIN and COUNT logic.

**My Verification:** Tested the report functions and documented six bugs and their fixes in BUGS.md.

## Entry 6 – Performance Optimization (Task 4)

**Prompt:** Help me optimize SQLite queries using indexes and EXPLAIN QUERY PLAN while respecting a maximum of four indexes.

**AI Assistance:** Suggested suitable indexes and query-plan analysis.

**My Verification:** Compared query plans and execution times before and after indexing. All three performance queries showed improvements.

## Entry 7 – Automated Testing and GitHub Actions

**Prompt:** Help me create automated Python tests using pytest and configure GitHub Actions to run them automatically.

**AI Assistance:** Suggested test cases, requirements.txt and a GitHub Actions workflow.

**My Verification:** Ran the automated test suite locally and achieved 20 passing tests. Pushed the project to GitHub and confirmed that GitHub Actions completed successfully.

## Reflection

ChatGPT was used as a development assistant for database design, SQL queries, Python implementation, debugging, performance optimization and automated testing. I reviewed the generated suggestions, implemented the code and verified the results through execution and testing.

AI assistance supported my learning and development, while the final implementation and verification were performed by me.</WritingBlock
