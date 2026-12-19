#!/usr/bin/env python3
"""Freelance Earnings Tracker - SQLite-backed CLI application.

Supports full CRUD for Clients, Gigs, Invoices, and Payments, keyword search,
paid/pending/overdue tracking, earnings summaries, and monthly income reports.
Uses only Python's standard library.
"""

from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any, Iterable, Sequence

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "freelance_tracker.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"
SEED_PATH = BASE_DIR / "seed.sql"

GIG_STATUSES = ("Active", "Completed", "Cancelled")
PAYMENT_METHODS = (
    "Bank Transfer",
    "Credit Card",
    "PayPal",
    "UPI",
    "Check",
    "Cash",
    "Other",
)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_date(value: str, field_name: str = "Date") -> str:
    """Validate ISO-8601 date string (YYYY-MM-DD)."""
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(f"{field_name} must be in YYYY-MM-DD format (got '{value}').") from exc
    return value


def validate_email(email: str) -> str:
    email = email.strip()
    if not EMAIL_RE.match(email):
        raise ValueError(f"Invalid email address: '{email}'.")
    return email


def format_currency(amount: float | None) -> str:
    val = float(amount or 0.0)
    return f"${val:,.2f}"


def format_table(headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> str:
    """Render rows as a clean aligned ASCII table."""
    materialized = [["" if cell is None else str(cell) for cell in row] for row in rows]
    if not materialized:
        return "(no records found)"
    widths = [len(h) for h in headers]
    for row in materialized:
        for idx, cell in enumerate(row):
            if idx < len(widths):
                widths[idx] = max(widths[idx], len(cell))
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    header_line = "| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |"
    data_lines = [
        "| " + " | ".join(row[i].ljust(widths[i]) for i in range(len(headers))) + " |"
        for row in materialized
    ]
    return "\n".join([sep, header_line, sep, *data_lines, sep])


class EarningsTracker:
    """Core database service layer for the Freelance Earnings Tracker."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "EarningsTracker":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()

    # ------------------------------------------------------------------
    # Schema & initialization
    # ------------------------------------------------------------------
    def init_db(self, load_seed: bool = False) -> None:
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        self.conn.executescript(schema_sql)
        self.conn.execute("PRAGMA foreign_keys = ON;")
        if load_seed:
            count = self.conn.execute("SELECT COUNT(*) FROM Clients").fetchone()[0]
            if count == 0:
                seed_sql = SEED_PATH.read_text(encoding="utf-8")
                self.conn.executescript(seed_sql)
                self.conn.execute("PRAGMA foreign_keys = ON;")
        self.sync_all_invoice_statuses()

    def ensure_schema(self) -> None:
        row = self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='Clients'"
        ).fetchone()
        if not row:
            self.init_db(load_seed=False)

    # ------------------------------------------------------------------
    # Status synchronization
    # ------------------------------------------------------------------
    def sync_invoice_status(self, invoice_id: int, as_of_date: str | None = None) -> str:
        """Recalculate and persist an invoice's payment status."""
        today_str = validate_date(as_of_date, "As-of date") if as_of_date else date.today().isoformat()
        row = self.conn.execute(
            """
            SELECT i.amount, i.due_date, COALESCE(SUM(p.amount_paid), 0) AS total_paid
            FROM Invoices i
            LEFT JOIN Payments p ON i.invoice_id = p.invoice_id
            WHERE i.invoice_id = ?
            GROUP BY i.invoice_id
            """,
            (invoice_id,),
        ).fetchone()
        if not row:
            raise ValueError(f"Invoice ID {invoice_id} not found.")

        amount = float(row["amount"])
        paid = float(row["total_paid"])
        due_date = str(row["due_date"])

        if paid >= amount - 0.005:
            status = "Paid"
        elif due_date < today_str:
            status = "Overdue"
        elif paid > 0.005:
            status = "Partially Paid"
        else:
            status = "Pending"

        self.conn.execute(
            "UPDATE Invoices SET status = ? WHERE invoice_id = ?",
            (status, invoice_id),
        )
        self.conn.commit()
        return status

    def sync_all_invoice_statuses(self, as_of_date: str | None = None) -> None:
        today_str = validate_date(as_of_date, "As-of date") if as_of_date else date.today().isoformat()
        ids = [r["invoice_id"] for r in self.conn.execute("SELECT invoice_id FROM Invoices").fetchall()]
        for invoice_id in ids:
            self.sync_invoice_status(invoice_id, as_of_date=today_str)

    # ------------------------------------------------------------------
    # Clients CRUD
    # ------------------------------------------------------------------
    def add_client(
        self,
        name: str,
        email: str,
        company: str | None = None,
        phone: str | None = None,
        address: str | None = None,
        created_date: str | None = None,
    ) -> int:
        name = name.strip()
        if not name:
            raise ValueError("Client name cannot be empty.")
        email = validate_email(email)
        created = validate_date(created_date, "Created date") if created_date else date.today().isoformat()
        cur = self.conn.execute(
            """
            INSERT INTO Clients (name, company, email, phone, address, created_date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (name, company or None, email, phone or None, address or None, created),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def list_clients(self) -> list[sqlite3.Row]:
        return self.conn.execute(
            """
            SELECT c.*, COUNT(g.gig_id) AS gig_count
            FROM Clients c
            LEFT JOIN Gigs g ON c.client_id = g.client_id
            GROUP BY c.client_id
            ORDER BY c.client_id ASC
            """
        ).fetchall()

    def get_client(self, client_id: int) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM Clients WHERE client_id = ?", (client_id,)).fetchone()

    def update_client(self, client_id: int, **fields: Any) -> bool:
        allowed = {"name", "company", "email", "phone", "address"}
        updates = {k: v for k, v in fields.items() if k in allowed and v is not None}
        if "email" in updates:
            updates["email"] = validate_email(str(updates["email"]))
        if "name" in updates:
            updates["name"] = str(updates["name"]).strip()
            if not updates["name"]:
                raise ValueError("Client name cannot be empty.")
        if not updates:
            return False
        clause = ", ".join(f"{col} = ?" for col in updates)
        cur = self.conn.execute(
            f"UPDATE Clients SET {clause} WHERE client_id = ?",
            (*updates.values(), client_id),
        )
        self.conn.commit()
        return cur.rowcount > 0

    def delete_client(self, client_id: int) -> bool:
        cur = self.conn.execute("DELETE FROM Clients WHERE client_id = ?", (client_id,))
        self.conn.commit()
        return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Gigs CRUD
    # ------------------------------------------------------------------
    def add_gig(
        self,
        client_id: int,
        title: str,
        category: str,
        agreed_rate: float,
        start_date: str,
        status: str = "Active",
        description: str | None = None,
        end_date: str | None = None,
    ) -> int:
        title = title.strip()
        category = category.strip()
        if not title or not category:
            raise ValueError("Gig title and category are required.")
        if agreed_rate < 0:
            raise ValueError("Agreed rate cannot be negative.")
        if status not in GIG_STATUSES:
            raise ValueError(f"Status must be one of {GIG_STATUSES}.")
        start_date = validate_date(start_date, "Start date")
        if end_date:
            end_date = validate_date(end_date, "End date")
            if end_date < start_date:
                raise ValueError("End date cannot be earlier than start date.")
        cur = self.conn.execute(
            """
            INSERT INTO Gigs (client_id, title, category, description, agreed_rate, status, start_date, end_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (client_id, title, category, description or None, float(agreed_rate), status, start_date, end_date or None),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def list_gigs(self, status: str | None = None, client_id: int | None = None) -> list[sqlite3.Row]:
        conditions: list[str] = []
        params: list[Any] = []
        if status:
            conditions.append("g.status = ?")
            params.append(status)
        if client_id is not None:
            conditions.append("g.client_id = ?")
            params.append(client_id)
        where_sql = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        return self.conn.execute(
            f"""
            SELECT g.*, c.name AS client_name
            FROM Gigs g
            JOIN Clients c ON g.client_id = c.client_id
            {where_sql}
            ORDER BY g.start_date DESC, g.gig_id DESC
            """,
            params,
        ).fetchall()

    def get_gig(self, gig_id: int) -> sqlite3.Row | None:
        return self.conn.execute(
            """
            SELECT g.*, c.name AS client_name
            FROM Gigs g
            JOIN Clients c ON g.client_id = c.client_id
            WHERE g.gig_id = ?
            """,
            (gig_id,),
        ).fetchone()

    def update_gig(self, gig_id: int, **fields: Any) -> bool:
        allowed = {"client_id", "title", "category", "description", "agreed_rate", "status", "start_date", "end_date"}
        updates = {k: v for k, v in fields.items() if k in allowed and v is not None}
        if "status" in updates and updates["status"] not in GIG_STATUSES:
            raise ValueError(f"Status must be one of {GIG_STATUSES}.")
        if "agreed_rate" in updates and float(updates["agreed_rate"]) < 0:
            raise ValueError("Agreed rate cannot be negative.")
        if "start_date" in updates:
            updates["start_date"] = validate_date(str(updates["start_date"]), "Start date")
        if "end_date" in updates and updates["end_date"] != "":
            updates["end_date"] = validate_date(str(updates["end_date"]), "End date")
        if not updates:
            return False
        clause = ", ".join(f"{col} = ?" for col in updates)
        cur = self.conn.execute(
            f"UPDATE Gigs SET {clause} WHERE gig_id = ?",
            (*updates.values(), gig_id),
        )
        self.conn.commit()
        return cur.rowcount > 0

    def delete_gig(self, gig_id: int) -> bool:
        cur = self.conn.execute("DELETE FROM Gigs WHERE gig_id = ?", (gig_id,))
        self.conn.commit()
        return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Invoices CRUD
    # ------------------------------------------------------------------
    def generate_invoice_number(self) -> str:
        year = date.today().year
        prefix = f"INV-{year}-"
        row = self.conn.execute(
            "SELECT invoice_number FROM Invoices WHERE invoice_number LIKE ? ORDER BY invoice_number DESC LIMIT 1",
            (f"{prefix}%",),
        ).fetchone()
        if not row:
            return f"{prefix}001"
        tail = str(row["invoice_number"]).replace(prefix, "")
        try:
            next_num = int(tail) + 1
        except ValueError:
            next_num = 1
        return f"{prefix}{next_num:03d}"

    def add_invoice(
        self,
        gig_id: int,
        invoice_number: str,
        issue_date: str,
        due_date: str,
        amount: float,
        notes: str | None = None,
    ) -> int:
        invoice_number = invoice_number.strip()
        if not invoice_number:
            raise ValueError("Invoice number is required.")
        issue_date = validate_date(issue_date, "Issue date")
        due_date = validate_date(due_date, "Due date")
        if due_date < issue_date:
            raise ValueError("Due date cannot be earlier than issue date.")
        if amount <= 0:
            raise ValueError("Invoice amount must be greater than zero.")
        initial_status = "Overdue" if due_date < date.today().isoformat() else "Pending"
        cur = self.conn.execute(
            """
            INSERT INTO Invoices (gig_id, invoice_number, issue_date, due_date, amount, status, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (gig_id, invoice_number, issue_date, due_date, float(amount), initial_status, notes or None),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def list_invoices(self, status_filter: str | None = None, as_of_date: str | None = None) -> list[sqlite3.Row]:
        today_str = validate_date(as_of_date, "As-of date") if as_of_date else date.today().isoformat()
        base_sql = """
            SELECT
                i.invoice_id,
                i.gig_id,
                i.invoice_number,
                c.name AS client_name,
                g.title AS gig_title,
                i.issue_date,
                i.due_date,
                i.amount,
                COALESCE(p.total_paid, 0) AS total_paid,
                ROUND(i.amount - COALESCE(p.total_paid, 0), 2) AS balance_due,
                CASE
                    WHEN COALESCE(p.total_paid, 0) >= i.amount - 0.005 THEN 'Paid'
                    WHEN i.due_date < ?                                THEN 'Overdue'
                    WHEN COALESCE(p.total_paid, 0) > 0.005             THEN 'Partially Paid'
                    ELSE 'Pending'
                END AS status,
                i.notes
            FROM Invoices i
            JOIN Gigs g ON i.gig_id = g.gig_id
            JOIN Clients c ON g.client_id = c.client_id
            LEFT JOIN (
                SELECT invoice_id, SUM(amount_paid) AS total_paid
                FROM Payments
                GROUP BY invoice_id
            ) p ON i.invoice_id = p.invoice_id
        """
        if status_filter:
            sql = f"SELECT * FROM ({base_sql}) sub WHERE sub.status = ? ORDER BY sub.due_date ASC"
            return self.conn.execute(sql, (today_str, status_filter)).fetchall()
        return self.conn.execute(f"{base_sql} ORDER BY i.due_date DESC, i.invoice_id DESC", (today_str,)).fetchall()

    def get_invoice(self, invoice_id: int) -> sqlite3.Row | None:
        return self.conn.execute(
            """
            SELECT i.*, g.title AS gig_title, c.name AS client_name,
                   COALESCE((SELECT SUM(amount_paid) FROM Payments p WHERE p.invoice_id = i.invoice_id), 0) AS total_paid
            FROM Invoices i
            JOIN Gigs g ON i.gig_id = g.gig_id
            JOIN Clients c ON g.client_id = c.client_id
            WHERE i.invoice_id = ?
            """,
            (invoice_id,),
        ).fetchone()

    def update_invoice(self, invoice_id: int, **fields: Any) -> bool:
        allowed = {"invoice_number", "issue_date", "due_date", "amount", "notes"}
        updates = {k: v for k, v in fields.items() if k in allowed and v is not None}
        if "issue_date" in updates:
            updates["issue_date"] = validate_date(str(updates["issue_date"]), "Issue date")
        if "due_date" in updates:
            updates["due_date"] = validate_date(str(updates["due_date"]), "Due date")
        if "amount" in updates and float(updates["amount"]) <= 0:
            raise ValueError("Invoice amount must be greater than zero.")
        if not updates:
            return False
        clause = ", ".join(f"{col} = ?" for col in updates)
        cur = self.conn.execute(
            f"UPDATE Invoices SET {clause} WHERE invoice_id = ?",
            (*updates.values(), invoice_id),
        )
        self.conn.commit()
        if cur.rowcount > 0:
            self.sync_invoice_status(invoice_id)
            return True
        return False

    def delete_invoice(self, invoice_id: int) -> bool:
        cur = self.conn.execute("DELETE FROM Invoices WHERE invoice_id = ?", (invoice_id,))
        self.conn.commit()
        return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Payments CRUD
    # ------------------------------------------------------------------
    def record_payment(
        self,
        invoice_id: int,
        payment_date: str,
        amount_paid: float,
        payment_method: str,
        reference_code: str | None = None,
        notes: str | None = None,
        allow_overpayment: bool = False,
    ) -> int:
        inv = self.get_invoice(invoice_id)
        if not inv:
            raise ValueError(f"Invoice ID {invoice_id} not found.")
        payment_date = validate_date(payment_date, "Payment date")
        if amount_paid <= 0:
            raise ValueError("Payment amount must be greater than zero.")
        if payment_method not in PAYMENT_METHODS:
            raise ValueError(f"Payment method must be one of {PAYMENT_METHODS}.")
        balance = float(inv["amount"]) - float(inv["total_paid"])
        if not allow_overpayment and amount_paid > balance + 0.005:
            raise ValueError(
                f"Payment ({format_currency(amount_paid)}) exceeds remaining balance ({format_currency(balance)})."
            )
        cur = self.conn.execute(
            """
            INSERT INTO Payments (invoice_id, payment_date, amount_paid, payment_method, reference_code, notes)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (invoice_id, payment_date, float(amount_paid), payment_method, reference_code or None, notes or None),
        )
        self.conn.commit()
        self.sync_invoice_status(invoice_id)
        return int(cur.lastrowid)

    def list_payments(self, invoice_id: int | None = None) -> list[sqlite3.Row]:
        where_sql = "WHERE p.invoice_id = ?" if invoice_id is not None else ""
        params: tuple[Any, ...] = (invoice_id,) if invoice_id is not None else ()
        return self.conn.execute(
            f"""
            SELECT p.*, i.invoice_number, c.name AS client_name, g.title AS gig_title
            FROM Payments p
            JOIN Invoices i ON p.invoice_id = i.invoice_id
            JOIN Gigs g ON i.gig_id = g.gig_id
            JOIN Clients c ON g.client_id = c.client_id
            {where_sql}
            ORDER BY p.payment_date DESC, p.payment_id DESC
            """,
            params,
        ).fetchall()

    def delete_payment(self, payment_id: int) -> bool:
        row = self.conn.execute("SELECT invoice_id FROM Payments WHERE payment_id = ?", (payment_id,)).fetchone()
        if not row:
            return False
        invoice_id = int(row["invoice_id"])
        self.conn.execute("DELETE FROM Payments WHERE payment_id = ?", (payment_id,))
        self.conn.commit()
        self.sync_invoice_status(invoice_id)
        return True

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------
    def search_records(self, keyword: str) -> dict[str, list[sqlite3.Row]]:
        term = f"%{keyword.strip()}%"
        clients = self.conn.execute(
            """
            SELECT client_id, name, company, email, phone
            FROM Clients
            WHERE name LIKE ? OR COALESCE(company, '') LIKE ? OR email LIKE ? OR COALESCE(address, '') LIKE ?
            ORDER BY name ASC
            """,
            (term, term, term, term),
        ).fetchall()
        gigs = self.conn.execute(
            """
            SELECT g.gig_id, c.name AS client_name, g.title, g.category, g.agreed_rate, g.status, g.start_date
            FROM Gigs g
            JOIN Clients c ON g.client_id = c.client_id
            WHERE g.title LIKE ? OR g.category LIKE ? OR COALESCE(g.description, '') LIKE ? OR c.name LIKE ?
            ORDER BY g.start_date DESC
            """,
            (term, term, term, term),
        ).fetchall()
        invoices = self.conn.execute(
            """
            SELECT i.invoice_id, i.invoice_number, c.name AS client_name, g.title AS gig_title,
                   i.amount, i.due_date, i.status
            FROM Invoices i
            JOIN Gigs g ON i.gig_id = g.gig_id
            JOIN Clients c ON g.client_id = c.client_id
            WHERE i.invoice_number LIKE ? OR COALESCE(i.notes, '') LIKE ? OR g.title LIKE ? OR c.name LIKE ?
            ORDER BY i.due_date DESC
            """,
            (term, term, term, term),
        ).fetchall()
        payments = self.conn.execute(
            """
            SELECT p.payment_id, i.invoice_number, p.payment_date, p.amount_paid, p.payment_method, p.reference_code
            FROM Payments p
            JOIN Invoices i ON p.invoice_id = i.invoice_id
            WHERE COALESCE(p.reference_code, '') LIKE ? OR p.payment_method LIKE ?
                  OR COALESCE(p.notes, '') LIKE ? OR i.invoice_number LIKE ?
            ORDER BY p.payment_date DESC
            """,
            (term, term, term, term),
        ).fetchall()
        return {"clients": clients, "gigs": gigs, "invoices": invoices, "payments": payments}

    # ------------------------------------------------------------------
    # Analytics & Reports
    # ------------------------------------------------------------------
    def get_earnings_summary(self, as_of_date: str | None = None) -> dict[str, Any]:
        today_str = validate_date(as_of_date, "As-of date") if as_of_date else date.today().isoformat()
        totals = self.conn.execute(
            """
            SELECT
                COUNT(DISTINCT i.invoice_id) AS invoice_count,
                COALESCE(SUM(i.amount), 0) AS total_invoiced,
                COALESCE(AVG(i.amount), 0) AS avg_invoice,
                COALESCE(SUM(CASE
                    WHEN COALESCE(p.total_paid, 0) < i.amount - 0.005 AND i.due_date < ?
                    THEN i.amount - COALESCE(p.total_paid, 0)
                    ELSE 0
                END), 0) AS total_overdue,
                COALESCE(SUM(CASE
                    WHEN COALESCE(p.total_paid, 0) < i.amount - 0.005 AND i.due_date >= ?
                    THEN i.amount - COALESCE(p.total_paid, 0)
                    ELSE 0
                END), 0) AS total_pending
            FROM Invoices i
            LEFT JOIN (
                SELECT invoice_id, SUM(amount_paid) AS total_paid
                FROM Payments
                GROUP BY invoice_id
            ) p ON i.invoice_id = p.invoice_id
            """,
            (today_str, today_str),
        ).fetchone()
        pay_stats = self.conn.execute(
            """
            SELECT
                COUNT(payment_id) AS payment_count,
                COALESCE(SUM(amount_paid), 0) AS total_earned,
                COALESCE(AVG(amount_paid), 0) AS avg_payment
            FROM Payments
            """
        ).fetchone()
        counts = self.conn.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM Clients) AS client_count,
                (SELECT COUNT(*) FROM Gigs) AS gig_count,
                (SELECT COUNT(*) FROM Gigs WHERE status = 'Active') AS active_gig_count
            """
        ).fetchone()
        return {
            "client_count": int(counts["client_count"]),
            "gig_count": int(counts["gig_count"]),
            "active_gig_count": int(counts["active_gig_count"]),
            "invoice_count": int(totals["invoice_count"]),
            "payment_count": int(pay_stats["payment_count"]),
            "total_invoiced": round(float(totals["total_invoiced"]), 2),
            "total_earned": round(float(pay_stats["total_earned"]), 2),
            "total_pending": round(float(totals["total_pending"]), 2),
            "total_overdue": round(float(totals["total_overdue"]), 2),
            "avg_invoice": round(float(totals["avg_invoice"]), 2),
            "avg_payment": round(float(pay_stats["avg_payment"]), 2),
        }

    def get_monthly_earnings_report(self, year: str | None = None) -> list[sqlite3.Row]:
        params: list[Any] = []
        where_sql = ""
        if year:
            where_sql = "WHERE strftime('%Y', p.payment_date) = ?"
            params.append(year)
        return self.conn.execute(
            f"""
            SELECT
                strftime('%Y-%m', p.payment_date) AS month,
                COUNT(p.payment_id) AS payment_count,
                ROUND(SUM(p.amount_paid), 2) AS total_earned,
                ROUND(AVG(p.amount_paid), 2) AS avg_payment
            FROM Payments p
            {where_sql}
            GROUP BY strftime('%Y-%m', p.payment_date)
            ORDER BY month ASC
            """,
            params,
        ).fetchall()

    def get_pending_and_overdue_report(self, as_of_date: str | None = None) -> list[sqlite3.Row]:
        today_str = validate_date(as_of_date, "As-of date") if as_of_date else date.today().isoformat()
        return self.conn.execute(
            """
            SELECT
                i.invoice_id,
                i.invoice_number,
                c.name AS client_name,
                g.title AS gig_title,
                i.issue_date,
                i.due_date,
                ROUND(i.amount, 2) AS invoice_amount,
                ROUND(COALESCE(p.total_paid, 0), 2) AS amount_paid,
                ROUND(i.amount - COALESCE(p.total_paid, 0), 2) AS balance_due,
                CASE
                    WHEN i.due_date < ? THEN 'Overdue'
                    WHEN COALESCE(p.total_paid, 0) > 0.005 THEN 'Partially Paid'
                    ELSE 'Pending'
                END AS status,
                CASE
                    WHEN i.due_date < ? THEN CAST(julianday(?) - julianday(i.due_date) AS INTEGER)
                    ELSE 0
                END AS days_overdue
            FROM Invoices i
            JOIN Gigs g ON i.gig_id = g.gig_id
            JOIN Clients c ON g.client_id = c.client_id
            LEFT JOIN (
                SELECT invoice_id, SUM(amount_paid) AS total_paid
                FROM Payments
                GROUP BY invoice_id
            ) p ON i.invoice_id = p.invoice_id
            WHERE (i.amount - COALESCE(p.total_paid, 0)) > 0.005
            ORDER BY i.due_date ASC
            """,
            (today_str, today_str, today_str),
        ).fetchall()

    def get_earnings_by_client(self) -> list[sqlite3.Row]:
        return self.conn.execute(
            """
            SELECT
                c.name AS client_name,
                COALESCE(c.company, '-') AS company,
                COUNT(DISTINCT g.gig_id) AS gig_count,
                ROUND(COALESCE(SUM(i.amount), 0), 2) AS total_invoiced,
                ROUND(COALESCE(SUM(p.total_paid), 0), 2) AS total_paid,
                ROUND(COALESCE(SUM(i.amount), 0) - COALESCE(SUM(p.total_paid), 0), 2) AS outstanding
            FROM Clients c
            LEFT JOIN Gigs g ON c.client_id = g.client_id
            LEFT JOIN Invoices i ON g.gig_id = i.gig_id
            LEFT JOIN (
                SELECT invoice_id, SUM(amount_paid) AS total_paid
                FROM Payments
                GROUP BY invoice_id
            ) p ON i.invoice_id = p.invoice_id
            GROUP BY c.client_id, c.name, c.company
            ORDER BY total_paid DESC
            """
        ).fetchall()

    def export_monthly_report_csv(self, output_path: str | Path, year: str | None = None) -> Path:
        rows = self.get_monthly_earnings_report(year=year)
        path = Path(output_path)
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["Month", "Payments", "Total Earned", "Average Payment"])
            for r in rows:
                writer.writerow([r["month"], r["payment_count"], f"{r['total_earned']:.2f}", f"{r['avg_payment']:.2f}"])
        return path


# ----------------------------------------------------------------------
# Interactive CLI helpers
# ----------------------------------------------------------------------
def prompt(label: str, default: str | None = None, required: bool = False) -> str:
    suffix = f" [{default}]" if default is not None else ""
    while True:
        val = input(f"{label}{suffix}: ").strip()
        if not val and default is not None:
            return default
        if not val and required:
            print("  This field is required.")
            continue
        return val


def prompt_int(label: str) -> int:
    while True:
        raw = input(f"{label}: ").strip()
        try:
            return int(raw)
        except ValueError:
            print("  Please enter a valid integer.")


def prompt_float(label: str, default: float | None = None) -> float:
    suffix = f" [{default:.2f}]" if default is not None else ""
    while True:
        raw = input(f"{label}{suffix}: ").strip()
        if not raw and default is not None:
            return default
        try:
            return float(raw)
        except ValueError:
            print("  Please enter a valid number.")


def prompt_choice(label: str, choices: Sequence[str], default: str | None = None) -> str:
    opts = "/".join(choices)
    while True:
        val = prompt(f"{label} ({opts})", default=default, required=default is None)
        for c in choices:
            if val.lower() == c.lower():
                return c
        print(f"  Invalid choice. Pick one of: {opts}")


def print_summary(tracker: EarningsTracker) -> None:
    s = tracker.get_earnings_summary()
    print("\n=== Earnings Summary ===")
    rows = [
        ("Clients", s["client_count"]),
        ("Gigs (Total / Active)", f"{s['gig_count']} / {s['active_gig_count']}"),
        ("Invoices Issued", s["invoice_count"]),
        ("Payments Received", s["payment_count"]),
        ("Total Invoiced", format_currency(s["total_invoiced"])),
        ("Total Earned (Collected)", format_currency(s["total_earned"])),
        ("Total Pending (Not Yet Due)", format_currency(s["total_pending"])),
        ("Total Overdue", format_currency(s["total_overdue"])),
        ("Average Invoice Amount", format_currency(s["avg_invoice"])),
        ("Average Payment Amount", format_currency(s["avg_payment"])),
    ]
    print(format_table(["Metric", "Value"], rows))


def print_monthly_report(tracker: EarningsTracker, year: str | None = None) -> None:
    rows = tracker.get_monthly_earnings_report(year=year)
    title = f"Monthly Income Report ({year})" if year else "Monthly Income Report (All Years)"
    print(f"\n=== {title} ===")
    table_rows = [
        [r["month"], r["payment_count"], format_currency(r["total_earned"]), format_currency(r["avg_payment"])]
        for r in rows
    ]
    print(format_table(["Month", "Payments", "Total Earned", "Avg Payment"], table_rows))
    if rows:
        total = sum(float(r["total_earned"]) for r in rows)
        print(f"Grand Total Collected: {format_currency(total)}")


def print_pending_report(tracker: EarningsTracker) -> None:
    rows = tracker.get_pending_and_overdue_report()
    print("\n=== Pending & Overdue Payments Report ===")
    table_rows = [
        [
            r["invoice_id"],
            r["invoice_number"],
            r["client_name"],
            r["gig_title"],
            r["due_date"],
            format_currency(r["invoice_amount"]),
            format_currency(r["amount_paid"]),
            format_currency(r["balance_due"]),
            r["status"],
            r["days_overdue"] if r["days_overdue"] > 0 else "-",
        ]
        for r in rows
    ]
    print(
        format_table(
            ["ID", "Invoice #", "Client", "Gig", "Due Date", "Amount", "Paid", "Balance", "Status", "Days Late"],
            table_rows,
        )
    )
    if rows:
        total_due = sum(float(r["balance_due"]) for r in rows)
        overdue_due = sum(float(r["balance_due"]) for r in rows if r["status"] == "Overdue")
        print(f"Total Outstanding: {format_currency(total_due)} | Overdue: {format_currency(overdue_due)}")


def print_search_results(tracker: EarningsTracker, keyword: str) -> None:
    results = tracker.search_records(keyword)
    print(f"\n=== Search Results for '{keyword}' ===")
    print("\n-- Clients --")
    print(
        format_table(
            ["ID", "Name", "Company", "Email", "Phone"],
            [[r["client_id"], r["name"], r["company"] or "-", r["email"], r["phone"] or "-"] for r in results["clients"]],
        )
    )
    print("\n-- Gigs --")
    print(
        format_table(
            ["ID", "Client", "Title", "Category", "Rate", "Status", "Start Date"],
            [
                [r["gig_id"], r["client_name"], r["title"], r["category"], format_currency(r["agreed_rate"]), r["status"], r["start_date"]]
                for r in results["gigs"]
            ],
        )
    )
    print("\n-- Invoices --")
    print(
        format_table(
            ["ID", "Invoice #", "Client", "Gig", "Amount", "Due Date", "Status"],
            [
                [r["invoice_id"], r["invoice_number"], r["client_name"], r["gig_title"], format_currency(r["amount"]), r["due_date"], r["status"]]
                for r in results["invoices"]
            ],
        )
    )
    print("\n-- Payments --")
    print(
        format_table(
            ["ID", "Invoice #", "Date", "Amount", "Method", "Reference"],
            [
                [r["payment_id"], r["invoice_number"], r["payment_date"], format_currency(r["amount_paid"]), r["payment_method"], r["reference_code"] or "-"]
                for r in results["payments"]
            ],
        )
    )


def print_clients(tracker: EarningsTracker) -> None:
    rows = tracker.list_clients()
    print(
        format_table(
            ["ID", "Name", "Company", "Email", "Phone", "Gigs", "Created"],
            [
                [r["client_id"], r["name"], r["company"] or "-", r["email"], r["phone"] or "-", r["gig_count"], r["created_date"]]
                for r in rows
            ],
        )
    )


def print_gigs(tracker: EarningsTracker, status: str | None = None) -> None:
    rows = tracker.list_gigs(status=status)
    print(
        format_table(
            ["ID", "Client", "Title", "Category", "Rate", "Status", "Start", "End"],
            [
                [r["gig_id"], r["client_name"], r["title"], r["category"], format_currency(r["agreed_rate"]), r["status"], r["start_date"], r["end_date"] or "-"]
                for r in rows
            ],
        )
    )


def print_invoices(tracker: EarningsTracker, status_filter: str | None = None) -> None:
    rows = tracker.list_invoices(status_filter=status_filter)
    print(
        format_table(
            ["ID", "Invoice #", "Client", "Gig", "Issue", "Due", "Amount", "Paid", "Balance", "Status"],
            [
                [
                    r["invoice_id"],
                    r["invoice_number"],
                    r["client_name"],
                    r["gig_title"],
                    r["issue_date"],
                    r["due_date"],
                    format_currency(r["amount"]),
                    format_currency(r["total_paid"]),
                    format_currency(r["balance_due"]),
                    r["status"],
                ]
                for r in rows
            ],
        )
    )


def print_payments(tracker: EarningsTracker) -> None:
    rows = tracker.list_payments()
    print(
        format_table(
            ["ID", "Invoice #", "Client", "Date", "Amount", "Method", "Reference"],
            [
                [
                    r["payment_id"],
                    r["invoice_number"],
                    r["client_name"],
                    r["payment_date"],
                    format_currency(r["amount_paid"]),
                    r["payment_method"],
                    r["reference_code"] or "-",
                ]
                for r in rows
            ],
        )
    )


def clients_menu(tracker: EarningsTracker) -> None:
    while True:
        print("\n--- Clients ---")
        print("1. View all clients  2. Add client  3. Update client  4. Delete client  0. Back")
        choice = input("Select: ").strip()
        try:
            if choice == "1":
                print_clients(tracker)
            elif choice == "2":
                name = prompt("Name", required=True)
                company = prompt("Company (optional)")
                email = prompt("Email", required=True)
                phone = prompt("Phone (optional)")
                address = prompt("Address (optional)")
                cid = tracker.add_client(name, email, company, phone, address)
                print(f"Added client #{cid}.")
            elif choice == "3":
                print_clients(tracker)
                cid = prompt_int("Client ID to update")
                existing = tracker.get_client(cid)
                if not existing:
                    print("Client not found.")
                    continue
                name = prompt("Name", default=existing["name"])
                company = prompt("Company", default=existing["company"] or "")
                email = prompt("Email", default=existing["email"])
                phone = prompt("Phone", default=existing["phone"] or "")
                address = prompt("Address", default=existing["address"] or "")
                tracker.update_client(cid, name=name, company=company or None, email=email, phone=phone or None, address=address or None)
                print("Client updated.")
            elif choice == "4":
                print_clients(tracker)
                cid = prompt_int("Client ID to delete")
                if tracker.delete_client(cid):
                    print("Client deleted.")
                else:
                    print("Client not found.")
            elif choice == "0":
                return
        except (ValueError, sqlite3.IntegrityError) as exc:
            print(f"Error: {exc}")


def gigs_menu(tracker: EarningsTracker) -> None:
    while True:
        print("\n--- Freelance Gigs ---")
        print("1. View all gigs  2. Add gig  3. Update gig  4. Delete gig  0. Back")
        choice = input("Select: ").strip()
        try:
            if choice == "1":
                print_gigs(tracker)
            elif choice == "2":
                print_clients(tracker)
                client_id = prompt_int("Client ID")
                title = prompt("Gig title", required=True)
                category = prompt("Category (e.g., Web Development, Design)", required=True)
                description = prompt("Description (optional)")
                rate = prompt_float("Agreed rate ($)")
                status = prompt_choice("Status", GIG_STATUSES, default="Active")
                start_date = prompt("Start date (YYYY-MM-DD)", default=date.today().isoformat())
                end_date = prompt("End date (YYYY-MM-DD, optional)")
                gid = tracker.add_gig(client_id, title, category, rate, start_date, status, description, end_date or None)
                print(f"Added gig #{gid}.")
            elif choice == "3":
                print_gigs(tracker)
                gid = prompt_int("Gig ID to update")
                existing = tracker.get_gig(gid)
                if not existing:
                    print("Gig not found.")
                    continue
                title = prompt("Title", default=existing["title"])
                category = prompt("Category", default=existing["category"])
                rate = prompt_float("Agreed rate ($)", default=float(existing["agreed_rate"]))
                status = prompt_choice("Status", GIG_STATUSES, default=existing["status"])
                end_date = prompt("End date (YYYY-MM-DD, blank to keep)", default=existing["end_date"] or "")
                tracker.update_gig(gid, title=title, category=category, agreed_rate=rate, status=status, end_date=end_date or None)
                print("Gig updated.")
            elif choice == "4":
                print_gigs(tracker)
                gid = prompt_int("Gig ID to delete")
                if tracker.delete_gig(gid):
                    print("Gig deleted.")
                else:
                    print("Gig not found.")
            elif choice == "0":
                return
        except (ValueError, sqlite3.IntegrityError) as exc:
            print(f"Error: {exc}")


def invoices_menu(tracker: EarningsTracker) -> None:
    while True:
        print("\n--- Invoices ---")
        print("1. View all  2. View pending/overdue  3. Create invoice  4. Update invoice  5. Delete invoice  0. Back")
        choice = input("Select: ").strip()
        try:
            if choice == "1":
                print_invoices(tracker)
            elif choice == "2":
                print_pending_report(tracker)
            elif choice == "3":
                print_gigs(tracker)
                gig_id = prompt_int("Gig ID")
                inv_num = prompt("Invoice number", default=tracker.generate_invoice_number())
                issue_date = prompt("Issue date (YYYY-MM-DD)", default=date.today().isoformat())
                due_date = prompt("Due date (YYYY-MM-DD)", required=True)
                amount = prompt_float("Amount ($)")
                notes = prompt("Notes (optional)")
                iid = tracker.add_invoice(gig_id, inv_num, issue_date, due_date, amount, notes)
                print(f"Created invoice #{iid} ({inv_num}).")
            elif choice == "4":
                print_invoices(tracker)
                iid = prompt_int("Invoice ID to update")
                existing = tracker.get_invoice(iid)
                if not existing:
                    print("Invoice not found.")
                    continue
                due_date = prompt("Due date (YYYY-MM-DD)", default=existing["due_date"])
                amount = prompt_float("Amount ($)", default=float(existing["amount"]))
                notes = prompt("Notes", default=existing["notes"] or "")
                tracker.update_invoice(iid, due_date=due_date, amount=amount, notes=notes or None)
                print("Invoice updated.")
            elif choice == "5":
                print_invoices(tracker)
                iid = prompt_int("Invoice ID to delete")
                if tracker.delete_invoice(iid):
                    print("Invoice deleted.")
                else:
                    print("Invoice not found.")
            elif choice == "0":
                return
        except (ValueError, sqlite3.IntegrityError) as exc:
            print(f"Error: {exc}")


def payments_menu(tracker: EarningsTracker) -> None:
    while True:
        print("\n--- Payments ---")
        print("1. View all payments  2. Record payment  3. Paid invoices  4. Delete payment  0. Back")
        choice = input("Select: ").strip()
        try:
            if choice == "1":
                print_payments(tracker)
            elif choice == "2":
                print_pending_report(tracker)
                iid = prompt_int("Invoice ID to pay")
                inv = tracker.get_invoice(iid)
                if not inv:
                    print("Invoice not found.")
                    continue
                balance = float(inv["amount"]) - float(inv["total_paid"])
                amount = prompt_float("Amount paid ($)", default=max(balance, 0.0))
                pdate = prompt("Payment date (YYYY-MM-DD)", default=date.today().isoformat())
                method = prompt_choice("Payment method", PAYMENT_METHODS, default="Bank Transfer")
                ref = prompt("Reference code (optional)")
                notes = prompt("Notes (optional)")
                pid = tracker.record_payment(iid, pdate, amount, method, ref, notes)
                print(f"Recorded payment #{pid}. Invoice status updated.")
            elif choice == "3":
                print_invoices(tracker, status_filter="Paid")
            elif choice == "4":
                print_payments(tracker)
                pid = prompt_int("Payment ID to delete")
                if tracker.delete_payment(pid):
                    print("Payment deleted and invoice status updated.")
                else:
                    print("Payment not found.")
            elif choice == "0":
                return
        except (ValueError, sqlite3.IntegrityError) as exc:
            print(f"Error: {exc}")


def reports_menu(tracker: EarningsTracker) -> None:
    while True:
        print("\n--- Reports ---")
        print("1. Earnings summary  2. Monthly income report  3. Pending & overdue  4. Earnings by client  5. Export monthly CSV  0. Back")
        choice = input("Select: ").strip()
        if choice == "1":
            print_summary(tracker)
        elif choice == "2":
            year = prompt("Filter by year (YYYY, blank for all)")
            print_monthly_report(tracker, year=year or None)
        elif choice == "3":
            print_pending_report(tracker)
        elif choice == "4":
            rows = tracker.get_earnings_by_client()
            print("\n=== Earnings by Client ===")
            print(
                format_table(
                    ["Client", "Company", "Gigs", "Invoiced", "Paid", "Outstanding"],
                    [
                        [
                            r["client_name"],
                            r["company"],
                            r["gig_count"],
                            format_currency(r["total_invoiced"]),
                            format_currency(r["total_paid"]),
                            format_currency(r["outstanding"]),
                        ]
                        for r in rows
                    ],
                )
            )
        elif choice == "5":
            year = prompt("Filter by year (YYYY, blank for all)")
            out = prompt("CSV file path", default=str(BASE_DIR / "monthly_earnings_report.csv"))
            saved = tracker.export_monthly_report_csv(out, year=year or None)
            print(f"Exported report to {saved}")
        elif choice == "0":
            return


def interactive_loop(tracker: EarningsTracker) -> None:
    while True:
        print("\n========================================")
        print("      FREELANCE EARNINGS TRACKER")
        print("========================================")
        print("1. Manage Clients")
        print("2. Manage Freelance Gigs")
        print("3. Manage Invoices")
        print("4. Track & Record Payments")
        print("5. Search Records")
        print("6. Reports & Total Earnings")
        print("0. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            clients_menu(tracker)
        elif choice == "2":
            gigs_menu(tracker)
        elif choice == "3":
            invoices_menu(tracker)
        elif choice == "4":
            payments_menu(tracker)
        elif choice == "5":
            term = prompt("Search keyword", required=True)
            print_search_results(tracker, term)
        elif choice == "6":
            reports_menu(tracker)
        elif choice == "0":
            print("Goodbye!")
            return
        else:
            print("Invalid option. Please try again.")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Freelance Earnings Tracker (SQLite CLI)")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="Path to SQLite database file")
    parser.add_argument("--init", action="store_true", help="Initialize database tables from schema.sql")
    parser.add_argument("--seed", action="store_true", help="Load sample data from seed.sql (if empty)")
    parser.add_argument("--summary", action="store_true", help="Print overall earnings summary and exit")
    parser.add_argument("--report", choices=("monthly", "pending"), help="Print a report and exit")
    parser.add_argument("--year", help="Optional YYYY filter for monthly report")
    parser.add_argument("--search", help="Search clients, gigs, invoices, and payments and exit")
    parser.add_argument("--export-csv", help="Export monthly income report to the given CSV path")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    with EarningsTracker(args.db) as tracker:
        if args.init or args.seed:
            tracker.init_db(load_seed=args.seed)
            print(f"Database ready at {tracker.db_path}")
            if not (args.summary or args.report or args.search or args.export_csv):
                return 0
        else:
            tracker.ensure_schema()

        ran_action = False
        if args.summary:
            print_summary(tracker)
            ran_action = True
        if args.report == "monthly":
            print_monthly_report(tracker, year=args.year)
            ran_action = True
        elif args.report == "pending":
            print_pending_report(tracker)
            ran_action = True
        if args.search:
            print_search_results(tracker, args.search)
            ran_action = True
        if args.export_csv:
            saved = tracker.export_monthly_report_csv(args.export_csv, year=args.year)
            print(f"Exported monthly report to {saved}")
            ran_action = True

        if not ran_action:
            interactive_loop(tracker)
    return 0


if __name__ == "__main__":
    sys.exit(main())
