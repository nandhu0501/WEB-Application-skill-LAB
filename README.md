# Freelance Earnings Tracker

A relational **SQLite** database and zero-dependency **Python CLI** for tracking freelance clients, gigs, invoices, payments, pending/overdue balances, and monthly income reports.

## Project Structure

- [schema.sql](schema.sql) — Relational schema creating `Clients`, `Gigs`, `Invoices`, and `Payments` with `INTEGER`, `TEXT`, `REAL`, and `DATE` columns plus `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, `UNIQUE`, and `CHECK` constraints.
- [seed.sql](seed.sql) — Realistic sample dataset spanning August–December 2026 (including Paid, Partially Paid, Pending, and Overdue invoices).
- [crud_examples.sql](crud_examples.sql) — Standalone SQL demonstration of `INSERT`, `SELECT`, `UPDATE`, and `DELETE` wrapped in a `ROLLBACK` transaction.
- [reports.sql](reports.sql) — Analytical SQL reports using `WHERE`, `ORDER BY`, `GROUP BY`, `JOIN`, `SUM()`, `COUNT()`, and `AVG()`.
- [tracker.py](tracker.py) — Interactive CLI and reusable Python service layer (`EarningsTracker`).
- [docs/](docs/) — Zero-dependency interactive Web Dashboard deployed to **GitHub Pages** (mirrors the SQLite schema, CRUD, constraints, search, overdue detection, monthly SVG chart, and CSV export).
- [.github/workflows/ci-and-deploy.yml](.github/workflows/ci-and-deploy.yml) — Runs unit tests + SQLite script verification and deploys `docs/` to GitHub Pages on every push to `main`.
- [test_tracker.py](tests/test_tracker.py) — Automated `unittest` suite verifying constraints, CRUD, search, overdue detection, summaries, and monthly reports.

## Database Schema (ER Diagram)

```mermaid
erDiagram
    Clients ||--o{ Gigs : commissions
    Gigs ||--o{ Invoices : billed_via
    Invoices ||--o{ Payments : settled_by

    Clients {
        INTEGER client_id PK
        TEXT name "NOT NULL"
        TEXT company
        TEXT email "NOT NULL UNIQUE"
        TEXT phone
        TEXT address
        DATE created_date "NOT NULL"
    }
    Gigs {
        INTEGER gig_id PK
        INTEGER client_id FK "NOT NULL"
        TEXT title "NOT NULL"
        TEXT category "NOT NULL"
        TEXT description
        REAL agreed_rate "NOT NULL"
        TEXT status "NOT NULL"
        DATE start_date "NOT NULL"
        DATE end_date
    }
    Invoices {
        INTEGER invoice_id PK
        INTEGER gig_id FK "NOT NULL"
        TEXT invoice_number "NOT NULL UNIQUE"
        DATE issue_date "NOT NULL"
        DATE due_date "NOT NULL"
        REAL amount "NOT NULL"
        TEXT status "NOT NULL"
        TEXT notes
    }
    Payments {
        INTEGER payment_id PK
        INTEGER invoice_id FK "NOT NULL"
        DATE payment_date "NOT NULL"
        REAL amount_paid "NOT NULL"
        TEXT payment_method "NOT NULL"
        TEXT reference_code
        TEXT notes
    }
```

## Quick Start

### 1. Initialize & Seed the Database

```bash
python3 tracker.py --init --seed
```

### 2. Run the Interactive CLI

```bash
python3 tracker.py
```

Menu options cover:
1. Manage Clients (Add, View, Update, Delete)
2. Manage Freelance Gigs (Add, View, Update, Delete)
3. Manage Invoices (Create, View, Filter Pending/Overdue, Update, Delete)
4. Track & Record Payments (Partial & full payments, auto-syncing Paid/Pending/Overdue status)
5. Search Records (across Clients, Gigs, Invoices, and Payments)
6. Reports & Total Earnings (Summary KPIs, Monthly Income, Pending/Overdue, Client Breakdown, CSV Export)

### 3. Direct CLI Flags

```bash
python3 tracker.py --summary
python3 tracker.py --report monthly
python3 tracker.py --report monthly --year 2026 --export-csv monthly_2026.csv
python3 tracker.py --report pending
python3 tracker.py --search "Design"
```

### 4. Run Pure SQL Scripts with `sqlite3`

```bash
sqlite3 -header -column freelance_tracker.db < reports.sql
sqlite3 -header -column freelance_tracker.db < crud_examples.sql
```

### 5. Run Tests

```bash
python3 -m unittest discover -s tests -v
```

## Requirements Coverage

| Requirement | Implementation |
| --- | --- |
| SQLite relational design (`Gigs`, `Clients`, `Invoices`, `Payments`) | `schema.sql` |
| Data types (`INTEGER`, `TEXT`, `REAL`, `DATE`) | All 4 types across all tables |
| Constraints (`PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`) | `schema.sql` + `PRAGMA foreign_keys = ON` |
| SQL commands (`CREATE`, `INSERT`, `SELECT`, `UPDATE`, `DELETE`) | `schema.sql`, `seed.sql`, `crud_examples.sql`, `tracker.py` |
| Clauses (`WHERE`, `ORDER BY`, `GROUP BY`, `JOIN`) | `reports.sql`, `tracker.py` |
| Aggregates (`SUM()`, `COUNT()`, `AVG()`) | `reports.sql`, `tracker.py` |
| Monthly earnings & pending/overdue reports | `reports.sql`, `tracker.py` (+ CSV export) |
| Search, total earnings, full CRUD | `tracker.py` |
