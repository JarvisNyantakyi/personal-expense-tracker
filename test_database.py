"""Tests for database.py.  Run with:  python -m unittest"""

import unittest

import database


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.conn = database.connect(":memory:")

    def test_default_categories_exist(self):
        self.assertIn("Food", database.get_categories(self.conn))

    def test_add_and_get_expense(self):
        database.add_expense(self.conn, "2026-11-10", "Lunch", "8.75", "Food")
        rows = database.get_expenses(self.conn)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][2], "Lunch")
        self.assertEqual(rows[0][3], 8.75)

    def test_total(self):
        database.add_expense(self.conn, "2026-11-10", "Lunch", "8.75", "Food")
        database.add_expense(self.conn, "2026-11-11", "Bus pass", "20", "Transportation")
        self.assertEqual(database.calculate_total(database.get_expenses(self.conn)), 28.75)

    def test_total_of_empty_list_is_zero(self):
        self.assertEqual(database.calculate_total([]), 0.0)

    def test_filter_by_category(self):
        database.add_expense(self.conn, "2026-11-10", "Lunch", "8.75", "Food")
        database.add_expense(self.conn, "2026-11-11", "Bus pass", "20", "Transportation")
        rows = database.get_expenses(self.conn, "Food")
        self.assertEqual([r[2] for r in rows], ["Lunch"])

    def test_rejects_bad_amount(self):
        for bad in ["abc", "0", "-5", ""]:
            with self.assertRaises(ValueError):
                database.add_expense(self.conn, "2026-11-10", "Lunch", bad, "Food")

    def test_rejects_empty_description(self):
        with self.assertRaises(ValueError):
            database.add_expense(self.conn, "2026-11-10", "   ", "5", "Food")

    def test_delete(self):
        database.add_expense(self.conn, "2026-11-10", "Lunch", "8.75", "Food")
        expense_id = database.get_expenses(self.conn)[0][0]
        database.delete_expense(self.conn, expense_id)
        self.assertEqual(database.get_expenses(self.conn), [])

    def test_total_by_category(self):
        database.add_expense(self.conn, "2026-11-10", "Lunch", "8.75", "Food")
        database.add_expense(self.conn, "2026-11-12", "Coffee", "3.25", "Food")
        self.assertEqual(database.total_by_category(self.conn), {"Food": 12.0})


if __name__ == "__main__":
    unittest.main()
