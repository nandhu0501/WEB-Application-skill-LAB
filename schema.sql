-- Freelance Earnings Tracker - Relational Database Schema (SQLite)
-- Enables foreign key constraint enforcement for the current connection.
PRAGMA foreign_keys = ON;

-- 1. Clients: Stores client contact and organization details
CREATE TABLE IF NOT EXISTS Clients (
    client_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    company       TEXT,
    email         TEXT    NOT NULL UNIQUE,
    phone         TEXT,
    address       TEXT,
    created_date  DATE    NOT NULL DEFAULT (DATE('now'))
);

-- 2. Gigs: Stores freelance projects linked to a client
CREATE TABLE IF NOT EXISTS Gigs (
    gig_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id     INTEGER NOT NULL,
    title         TEXT    NOT NULL,
    category      TEXT    NOT NULL,
    description   TEXT,
    agreed_rate   REAL    NOT NULL CHECK (agreed_rate >= 0),
    status        TEXT    NOT NULL DEFAULT 'Active'
                  CHECK (status IN ('Active', 'Completed', 'Cancelled')),
    start_date    DATE    NOT NULL,
    end_date      DATE,
    FOREIGN KEY (client_id) REFERENCES Clients(client_id) ON DELETE RESTRICT,
    CHECK (end_date IS NULL OR end_date >= start_date)
);

-- 3. Invoices: Stores billing records issued for freelance gigs
CREATE TABLE IF NOT EXISTS Invoices (
    invoice_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    gig_id         INTEGER NOT NULL,
    invoice_number TEXT    NOT NULL UNIQUE,
    issue_date     DATE    NOT NULL,
    due_date       DATE    NOT NULL,
    amount         REAL    NOT NULL CHECK (amount > 0),
    status         TEXT    NOT NULL DEFAULT 'Pending'
                   CHECK (status IN ('Pending', 'Partially Paid', 'Paid', 'Overdue')),
    notes          TEXT,
    FOREIGN KEY (gig_id) REFERENCES Gigs(gig_id) ON DELETE RESTRICT,
    CHECK (due_date >= issue_date)
);

-- 4. Payments: Stores payments received against invoices (supports partial payments)
CREATE TABLE IF NOT EXISTS Payments (
    payment_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id     INTEGER NOT NULL,
    payment_date   DATE    NOT NULL,
    amount_paid    REAL    NOT NULL CHECK (amount_paid > 0),
    payment_method TEXT    NOT NULL
                   CHECK (payment_method IN ('Bank Transfer', 'Credit Card', 'PayPal', 'UPI', 'Check', 'Cash', 'Other')),
    reference_code TEXT,
    notes          TEXT,
    FOREIGN KEY (invoice_id) REFERENCES Invoices(invoice_id) ON DELETE CASCADE
);

-- Helpful indexes for faster JOIN, WHERE, and GROUP BY queries
CREATE INDEX IF NOT EXISTS idx_gigs_client_id      ON Gigs(client_id);
CREATE INDEX IF NOT EXISTS idx_invoices_gig_id     ON Invoices(gig_id);
CREATE INDEX IF NOT EXISTS idx_invoices_status     ON Invoices(status);
CREATE INDEX IF NOT EXISTS idx_invoices_due_date   ON Invoices(due_date);
CREATE INDEX IF NOT EXISTS idx_payments_invoice_id ON Payments(invoice_id);
CREATE INDEX IF NOT EXISTS idx_payments_date       ON Payments(payment_date);
