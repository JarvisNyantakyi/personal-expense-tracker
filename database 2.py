"""Database code for the Personal Expense Tracker.

All data is saved in a SQLite file (expenses.db) so it is still there
after the app is closed.
"""

import sqlite3

DEFAULT_CATEGORIES = ["Food", "Transportation", "School Supplies",
                      "Entertainment", "Bills", "Other"]


def connect(db_path="expenses.db"):
    """Open the database and create the tables if they do not exist yet."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT NOT NULL,
            description TEXT NOT NULL,
            amount      REAL NOT NULL CHECK (amount > 0),
            category_id INTEGER NOT NULL REFERENCES categories(id)
        )
    """)
    for name in DEFAULT_CATEGORIES:
        conn.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (name,))
    conn.commit()
    return conn


def get_categories(conn):
    rows = conn.execute("SELECT name FROM categories ORDER BY id").fetchall()
    return [row[0] for row in rows]


def add_expense(conn, date, description, amount, category):
    """Save one expense. Raises ValueError if the input is not valid."""
    description = description.strip()
    if not description:
        raise ValueError("Please enter a description.")
    try:
        amount = round(float(amount), 2)
    except (TypeError, ValueError):
        raise ValueError("Amount must be a number, like 12.50.")
    if amount <= 0:
        raise ValueError("Amount must be greater than 0.")

    row = conn.execute("SELECT id FROM categories WHERE name = ?", (category,)).fetchone()
    if row is None:
        raise ValueError("Please choose a category.")

    conn.execute(
        "INSERT INTO expenses (date, description, amount, category_id) VALUES (?, ?, ?, ?)",
        (date, description, amount, row[0]),
    )
    conn.commit()


def get_expenses(conn, category=None):
    """Return (id, date, description, amount, category) rows, newest first."""
    sql = """
        SELECT e.id, e.date, e.description, e.amount, c.name
        FROM expenses e JOIN categories c ON e.category_id = c.id
    """
    params = ()
    if category and category != "All":
        sql += " WHERE c.name = ?"
        params = (category,)
    sql += " ORDER BY e.date DESC, e.id DESC"
    return conn.execute(sql, params).fetchall()


def delete_expense(conn, expense_id):
    conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()


def calculate_total(expenses):
    """Add up the amounts of a list of expense rows (Jarvis's feature)."""
    total = 0.0
    for expense in expenses:
        total += expense[3]
    return round(total, 2)


def total_by_category(conn):
    """Return a dictionary like {"Food": 42.5, "Bills": 60.0}."""
    rows = conn.execute("""
        SELECT c.name, SUM(e.amount)
        FROM expenses e JOIN categories c ON e.category_id = c.id
        GROUP BY c.name ORDER BY SUM(e.amount) DESC
    """).fetchall()
    return {name: round(amount, 2) for name, amount in rows}
