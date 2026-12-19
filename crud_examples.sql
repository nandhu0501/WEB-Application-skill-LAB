-- Freelance Earnings Tracker - SQL CRUD Operations Reference
-- Demonstrates CREATE (see schema.sql), INSERT, SELECT, UPDATE, and DELETE.
-- Wrapped in a transaction ending with ROLLBACK so you can run it safely against
-- a seeded database without altering existing records.

PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- 1. INSERT: Add a new client, gig, invoice, and payment
INSERT INTO Clients (name, company, email, phone, address, created_date)
VALUES ('Maya Krishnan', 'Pulse Digital', 'maya@pulsedigital.in', '+91-98450-55443', 'Chennai, IN', '2026-12-19');

INSERT INTO Gigs (client_id, title, category, description, agreed_rate, status, start_date, end_date)
VALUES (
    (SELECT client_id FROM Clients WHERE email = 'maya@pulsedigital.in'),
    'Landing Page Optimization',
    'Web Development',
    'Speed tuning and responsive layout refresh',
    1100.00,
    'Active',
    '2026-12-19',
    NULL
);

INSERT INTO Invoices (gig_id, invoice_number, issue_date, due_date, amount, status, notes)
VALUES (
    (SELECT gig_id FROM Gigs WHERE title = 'Landing Page Optimization'),
    'INV-2026-999',
    '2026-12-19',
    '2027-01-02',
    1100.00,
    'Pending',
    'Demo invoice for CRUD verification'
);

INSERT INTO Payments (invoice_id, payment_date, amount_paid, payment_method, reference_code, notes)
VALUES (
    (SELECT invoice_id FROM Invoices WHERE invoice_number = 'INV-2026-999'),
    '2026-12-19',
    1100.00,
    'UPI',
    'UPI-DEMO-999',
    'Full settlement'
);

-- 2. SELECT: Retrieve the newly inserted records using JOIN and WHERE
SELECT
    c.name            AS client_name,
    g.title           AS gig_title,
    i.invoice_number,
    i.amount          AS invoice_amount,
    p.amount_paid,
    p.payment_method,
    i.status
FROM Clients c
JOIN Gigs g     ON c.client_id = g.client_id
JOIN Invoices i ON g.gig_id = i.gig_id
LEFT JOIN Payments p ON i.invoice_id = p.invoice_id
WHERE i.invoice_number = 'INV-2026-999';

-- 3. UPDATE: Modify gig details, client phone, and invoice status
UPDATE Clients
SET phone = '+91-98450-99000'
WHERE email = 'maya@pulsedigital.in';

UPDATE Gigs
SET status = 'Completed',
    agreed_rate = 1250.00,
    end_date = '2026-12-19'
WHERE title = 'Landing Page Optimization';

UPDATE Invoices
SET status = 'Paid',
    notes = 'Updated after receiving UPI payment'
WHERE invoice_number = 'INV-2026-999';

SELECT client_id, name, phone FROM Clients WHERE email = 'maya@pulsedigital.in';
SELECT gig_id, title, agreed_rate, status, end_date FROM Gigs WHERE title = 'Landing Page Optimization';
SELECT invoice_id, invoice_number, status, notes FROM Invoices WHERE invoice_number = 'INV-2026-999';

-- 4. DELETE: Remove records in dependency order (Payments -> Invoices -> Gigs -> Clients)
DELETE FROM Payments
WHERE reference_code = 'UPI-DEMO-999';

DELETE FROM Invoices
WHERE invoice_number = 'INV-2026-999';

DELETE FROM Gigs
WHERE title = 'Landing Page Optimization';

DELETE FROM Clients
WHERE email = 'maya@pulsedigital.in';

ROLLBACK;
