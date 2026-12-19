-- Freelance Earnings Tracker - Sample Seed Data
-- Run after schema.sql to populate realistic records across multiple months in 2026.
PRAGMA foreign_keys = ON;

-- Clients
INSERT INTO Clients (name, company, email, phone, address, created_date) VALUES
    ('Aarav Mehta',    'Vertex Labs',      'aarav@vertexlabs.io',     '+91-98200-11223', 'Bengaluru, IN', '2026-07-05'),
    ('Elena Rostova',  'Northstar Media',  'elena@northstarmedia.co', '+1-415-555-0192', 'San Francisco, US', '2026-07-18'),
    ('Liam O''Connor', 'Harbor Analytics', 'liam@harboranalytics.uk', '+44-20-7946-0821','London, UK', '2026-08-10'),
    ('Sofia Alvarez',  'Verde Commerce',   'sofia@verdecommerce.com', '+1-512-555-0148', 'Austin, US', '2026-09-02'),
    ('Noah Takahashi', 'Kuro Studio',      'noah@kurostudio.jp',      '+81-3-5555-0174', 'Tokyo, JP', '2026-10-12');

-- Gigs
INSERT INTO Gigs (client_id, title, category, description, agreed_rate, status, start_date, end_date) VALUES
    (1, 'SaaS Dashboard Redesign',      'UI/UX Design',    'Design system and analytics views in Figma',        2400.00, 'Completed', '2026-07-10', '2026-08-05'),
    (2, 'Editorial CMS Migration',      'Web Development', 'Migrate legacy blog to headless CMS + Next.js',   3600.00, 'Completed', '2026-07-22', '2026-09-10'),
    (3, 'Executive KPI SQL Pipeline',   'Data Engineering','Build SQLite/Postgres reporting pipeline',         1850.00, 'Completed', '2026-08-15', '2026-09-05'),
    (4, 'Checkout Conversion Audit',    'Consulting',      'Funnel analysis, copy edits, and UX fixes',       1200.00, 'Completed', '2026-09-08', '2026-09-25'),
    (1, 'Mobile App Design Polish',     'UI/UX Design',    'iOS/Android screen refinement and prototypes',      1600.00, 'Completed', '2026-10-01', '2026-10-28'),
    (5, 'Portfolio Site Build',         'Web Development', 'Interactive showcase site with animation',          2800.00, 'Active',    '2026-10-20', NULL),
    (2, 'Monthly Performance Retainer', 'Consulting',      'Core Web Vitals and SEO monitoring retainer',      950.00, 'Active',    '2026-11-01', NULL),
    (3, 'Automated Billing Export',     'Backend Dev',     'CSV and PDF invoice export microservice',         2100.00, 'Active',    '2026-11-18', NULL);

-- Invoices (mix of Paid, Partially Paid, Pending, and Overdue relative to Dec 2026)
INSERT INTO Invoices (gig_id, invoice_number, issue_date, due_date, amount, status, notes) VALUES
    (1, 'INV-2026-001', '2026-08-06', '2026-08-20', 2400.00, 'Paid',           'Full project fee for SaaS dashboard'),
    (2, 'INV-2026-002', '2026-08-15', '2026-08-30', 1800.00, 'Paid',           '50% milestone deposit'),
    (2, 'INV-2026-003', '2026-09-12', '2026-09-27', 1800.00, 'Paid',           'Final 50% milestone upon launch'),
    (3, 'INV-2026-004', '2026-09-06', '2026-09-21', 1850.00, 'Paid',           'KPI pipeline delivery'),
    (4, 'INV-2026-005', '2026-09-28', '2026-10-12', 1200.00, 'Paid',           'Conversion audit deliverable'),
    (5, 'INV-2026-006', '2026-10-30', '2026-11-15', 1600.00, 'Paid',           'Mobile design handoff'),
    (6, 'INV-2026-007', '2026-11-02', '2026-11-20', 1400.00, 'Partially Paid', 'Deposit invoice (half received, balance overdue)'),
    (7, 'INV-2026-008', '2026-11-15', '2026-11-30',  950.00, 'Overdue',        'November retainer invoice'),
    (8, 'INV-2026-009', '2026-12-05', '2026-12-28', 1050.00, 'Pending',        'Milestone 1 billing export API'),
    (6, 'INV-2026-010', '2026-12-10', '2027-01-05', 1400.00, 'Pending',        'Milestone 2 final site launch');

-- Payments
INSERT INTO Payments (invoice_id, payment_date, amount_paid, payment_method, reference_code, notes) VALUES
    (1, '2026-08-18', 2400.00, 'UPI',           'UPI-884120',   'Settled ahead of due date'),
    (2, '2026-08-28', 1800.00, 'Bank Transfer', 'WIRE-2026-44', 'Deposit received'),
    (3, '2026-09-25', 1800.00, 'Bank Transfer', 'WIRE-2026-61', 'Final payment received'),
    (4, '2026-09-20', 1850.00, 'PayPal',        'PP-90123A',    'Paid via PayPal invoice'),
    (5, '2026-10-10', 1200.00, 'Credit Card',   'STR-44219',    'Card settlement'),
    (6, '2026-11-12', 1600.00, 'UPI',           'UPI-923411',   'Full mobile polish payment'),
    (7, '2026-11-18',  700.00, 'Bank Transfer', 'WIRE-2026-88', 'Partial 50% transfer');
