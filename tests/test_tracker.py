"""Automated tests for the Freelance Earnings Tracker."""

from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from tracker import EarningsTracker


class TestEarningsTracker(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test_tracker.db"
        self.tracker = EarningsTracker(self.db_path)
        self.tracker.init_db(load_seed=False)

    def tearDown(self) -> None:
        self.tracker.close()
        self.tmpdir.cleanup()

    def test_foreign_key_and_not_null_constraints(self) -> None:
        with self.assertRaises(sqlite3.IntegrityError):
            self.tracker.add_gig(
                client_id=999,
                title="Orphan Gig",
                category="Backend",
                agreed_rate=500.0,
                start_date="2026-10-01",
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.tracker.conn.execute(
                "INSERT INTO Clients (name, email) VALUES (?, NULL)",
                ("No Email",),
            )

    def test_client_and_gig_crud_and_delete_protection(self) -> None:
        cid = self.tracker.add_client("Priya Nair", "priya@example.com", company="Nair Co")
        self.assertTrue(self.tracker.update_client(cid, phone="+91-90000-11111"))
        client = self.tracker.get_client(cid)
        self.assertEqual(client["phone"], "+91-90000-11111")

        gid = self.tracker.add_gig(
            client_id=cid,
            title="API Integration",
            category="Backend Dev",
            agreed_rate=1500.0,
            start_date="2026-10-01",
        )
        # ON DELETE RESTRICT prevents deleting a client with existing gigs
        with self.assertRaises(sqlite3.IntegrityError):
            self.tracker.delete_client(cid)

        self.assertTrue(self.tracker.update_gig(gid, status="Completed", end_date="2026-10-20"))
        self.assertEqual(self.tracker.get_gig(gid)["status"], "Completed")
        self.assertTrue(self.tracker.delete_gig(gid))
        self.assertTrue(self.tracker.delete_client(cid))

    def test_invoice_payment_status_lifecycle(self) -> None:
        cid = self.tracker.add_client("Alex Kim", "alex@example.com")
        gid = self.tracker.add_gig(cid, "Brand Site", "Web Development", 1000.0, "2026-10-01")
        iid = self.tracker.add_invoice(gid, "INV-T-001", "2026-10-05", "2026-10-20", 1000.0)

        # Past due with zero payment -> Overdue
        self.assertEqual(self.tracker.sync_invoice_status(iid, as_of_date="2026-11-01"), "Overdue")
        # Not yet due with partial payment -> Partially Paid
        pid1 = self.tracker.record_payment(iid, "2026-10-10", 400.0, "Bank Transfer")
        self.assertEqual(self.tracker.sync_invoice_status(iid, as_of_date="2026-10-15"), "Partially Paid")
        # Overpayment blocked
        with self.assertRaises(ValueError):
            self.tracker.record_payment(iid, "2026-10-12", 700.0, "PayPal")
        # Remaining payment marks Paid
        self.tracker.record_payment(iid, "2026-10-18", 600.0, "UPI")
        self.assertEqual(self.tracker.get_invoice(iid)["status"], "Paid")
        # Deleting a payment re-opens the invoice status
        self.assertTrue(self.tracker.delete_payment(pid1))
        self.assertEqual(self.tracker.sync_invoice_status(iid, as_of_date="2026-10-19"), "Partially Paid")

    def test_seeded_reports_and_search(self) -> None:
        self.tracker.init_db(load_seed=True)
        summary = self.tracker.get_earnings_summary(as_of_date="2026-12-19")
        self.assertEqual(summary["client_count"], 5)
        self.assertEqual(summary["gig_count"], 8)
        self.assertEqual(summary["invoice_count"], 10)
        self.assertAlmostEqual(summary["total_invoiced"], 15450.00, places=2)
        self.assertAlmostEqual(summary["total_earned"], 11350.00, places=2)
        self.assertAlmostEqual(summary["total_overdue"], 1650.00, places=2)
        self.assertAlmostEqual(summary["total_pending"], 2450.00, places=2)

        monthly = self.tracker.get_monthly_earnings_report(year="2026")
        months = [r["month"] for r in monthly]
        self.assertEqual(months, ["2026-08", "2026-09", "2026-10", "2026-11"])
        self.assertAlmostEqual(monthly[0]["total_earned"], 4200.00, places=2)

        pending = self.tracker.get_pending_and_overdue_report(as_of_date="2026-12-19")
        self.assertEqual(len(pending), 4)
        statuses = {r["invoice_number"]: r["status"] for r in pending}
        self.assertEqual(statuses["INV-2026-007"], "Overdue")
        self.assertEqual(statuses["INV-2026-008"], "Overdue")
        self.assertEqual(statuses["INV-2026-009"], "Pending")
        self.assertEqual(statuses["INV-2026-010"], "Pending")

        search = self.tracker.search_records("Design")
        self.assertEqual(len(search["gigs"]), 2)

        csv_out = Path(self.tmpdir.name) / "monthly.csv"
        self.tracker.export_monthly_report_csv(csv_out, year="2026")
        self.assertTrue(csv_out.exists())
        content = csv_out.read_text(encoding="utf-8")
        self.assertIn("2026-08,2,4200.00,2100.00", content)


if __name__ == "__main__":
    unittest.main()
