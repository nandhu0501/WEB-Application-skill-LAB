-- Freelance Earnings Tracker - Reporting & Analytical SQL Queries
-- Demonstrates WHERE, ORDER BY, GROUP BY, JOIN, SUM(), COUNT(), and AVG().
-- Run with: sqlite3 -header -column freelance_tracker.db < reports.sql

PRAGMA foreign_keys = ON;

-- 1. Total Earnings Summary (overall KPIs)
SELECT '=== 1. OVERALL EARNINGS SUMMARY ===' AS report_section;

SELECT
    COUNT(DISTINCT i.invoice_id)                                   AS total_invoices,
    ROUND(SUM(i.amount), 2)                                        AS total_invoiced,
    ROUND(COALESCE(SUM(p.total_paid), 0), 2)                       AS total_earned,
    ROUND(SUM(i.amount) - COALESCE(SUM(p.total_paid), 0), 2)       AS total_outstanding,
    ROUND(AVG(i.amount), 2)                                        AS avg_invoice_amount
FROM Invoices i
LEFT JOIN (
    SELECT invoice_id, SUM(amount_paid) AS total_paid
    FROM Payments
    GROUP BY invoice_id
) p ON i.invoice_id = p.invoice_id;

-- 2. Monthly Earnings Report (based on actual payments received)
SELECT '=== 2. MONTHLY EARNINGS REPORT (PAYMENTS RECEIVED) ===' AS report_section;

SELECT
    strftime('%Y-%m', p.payment_date) AS month,
    COUNT(p.payment_id)               AS payment_count,
    ROUND(SUM(p.amount_paid), 2)      AS monthly_earnings,
    ROUND(AVG(p.amount_paid), 2)      AS avg_payment
FROM Payments p
GROUP BY strftime('%Y-%m', p.payment_date)
ORDER BY month ASC;

-- 3. Monthly Invoiced vs. Collected Report
SELECT '=== 3. MONTHLY INVOICED VS. COLLECTED ===' AS report_section;

SELECT
    strftime('%Y-%m', i.issue_date)                              AS issue_month,
    COUNT(i.invoice_id)                                          AS invoice_count,
    ROUND(SUM(i.amount), 2)                                      AS invoiced_total,
    ROUND(COALESCE(SUM(p.total_paid), 0), 2)                     AS collected_from_cohort,
    ROUND(SUM(i.amount) - COALESCE(SUM(p.total_paid), 0), 2)     AS unpaid_balance
FROM Invoices i
LEFT JOIN (
    SELECT invoice_id, SUM(amount_paid) AS total_paid
    FROM Payments
    GROUP BY invoice_id
) p ON i.invoice_id = p.invoice_id
GROUP BY strftime('%Y-%m', i.issue_date)
ORDER BY issue_month ASC;

-- 4. Pending and Overdue Payments Report (dynamic status check against today)
SELECT '=== 4. PENDING & OVERDUE PAYMENTS REPORT ===' AS report_section;

SELECT
    i.invoice_number,
    c.name                                                   AS client_name,
    g.title                                                  AS gig_title,
    i.issue_date,
    i.due_date,
    ROUND(i.amount, 2)                                       AS invoice_amount,
    ROUND(COALESCE(p.total_paid, 0), 2)                      AS amount_paid,
    ROUND(i.amount - COALESCE(p.total_paid, 0), 2)           AS balance_due,
    CASE
        WHEN COALESCE(p.total_paid, 0) >= i.amount THEN 'Paid'
        WHEN i.due_date < DATE('now')              THEN 'Overdue'
        WHEN COALESCE(p.total_paid, 0) > 0         THEN 'Partially Paid'
        ELSE 'Pending'
    END                                                      AS payment_status
FROM Invoices i
JOIN Gigs g    ON i.gig_id = g.gig_id
JOIN Clients c ON g.client_id = c.client_id
LEFT JOIN (
    SELECT invoice_id, SUM(amount_paid) AS total_paid
    FROM Payments
    GROUP BY invoice_id
) p ON i.invoice_id = p.invoice_id
WHERE (i.amount - COALESCE(p.total_paid, 0)) > 0.005
ORDER BY i.due_date ASC;

-- 5. Earnings Breakdown by Client
SELECT '=== 5. EARNINGS BY CLIENT ===' AS report_section;

SELECT
    c.client_id,
    c.name                                   AS client_name,
    COALESCE(c.company, '-')                 AS company,
    COUNT(DISTINCT g.gig_id)                 AS total_gigs,
    COUNT(DISTINCT i.invoice_id)             AS total_invoices,
    ROUND(COALESCE(SUM(i.amount), 0), 2)     AS total_invoiced,
    ROUND(COALESCE(SUM(p.total_paid), 0), 2) AS total_paid,
    ROUND(COALESCE(SUM(i.amount), 0) - COALESCE(SUM(p.total_paid), 0), 2) AS outstanding
FROM Clients c
LEFT JOIN Gigs g     ON c.client_id = g.client_id
LEFT JOIN Invoices i ON g.gig_id = i.gig_id
LEFT JOIN (
    SELECT invoice_id, SUM(amount_paid) AS total_paid
    FROM Payments
    GROUP BY invoice_id
) p ON i.invoice_id = p.invoice_id
GROUP BY c.client_id, c.name, c.company
ORDER BY total_paid DESC;

-- 6. Earnings Breakdown by Gig Category
SELECT '=== 6. EARNINGS BY GIG CATEGORY ===' AS report_section;

SELECT
    g.category,
    COUNT(g.gig_id)                          AS gig_count,
    ROUND(AVG(g.agreed_rate), 2)             AS avg_gig_rate,
    ROUND(COALESCE(SUM(gp.collected), 0), 2) AS total_collected
FROM Gigs g
LEFT JOIN (
    SELECT i.gig_id, SUM(p.amount_paid) AS collected
    FROM Invoices i
    JOIN Payments p ON i.invoice_id = p.invoice_id
    GROUP BY i.gig_id
) gp ON g.gig_id = gp.gig_id
GROUP BY g.category
ORDER BY total_collected DESC;

-- 7. Sample Search Query (keyword search across clients, gigs, and invoices)
SELECT '=== 7. SAMPLE SEARCH: "Design" ===' AS report_section;

SELECT
    c.name           AS client_name,
    g.title          AS gig_title,
    g.category,
    i.invoice_number,
    ROUND(i.amount, 2) AS amount,
    i.status
FROM Gigs g
JOIN Clients c      ON g.client_id = c.client_id
LEFT JOIN Invoices i ON g.gig_id = i.gig_id
WHERE c.name LIKE '%Design%'
   OR g.title LIKE '%Design%'
   OR g.category LIKE '%Design%'
   OR COALESCE(g.description, '') LIKE '%Design%'
ORDER BY g.start_date DESC;
