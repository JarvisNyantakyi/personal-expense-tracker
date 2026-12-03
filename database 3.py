import sqlite3

DEFAULT_CATEGORIES = ["Food", "Transportation", "School Supplies",
                      "Entertainment", "Bills", "Other"]

# TODO: clean this up later, works for now
def connect(db_path="expenses.db"):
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

def calculate_total(expenses):
    # Jarvis's feature - adds up totals
    tot = 0.0
    for e in expenses:
        tot += e[3]
    return round(tot, 2)

def get_categories(conn):
    rows = conn.execute("SELECT name FROM categories ORDER BY id").fetchall()
    return [r[0] for r in rows]

def add_expense(conn, date, description, amount, category):
    desc = description.strip()
    if not desc:
        raise ValueError("Please enter a description.")
    try:
        amt = round(float(amount), 2)
    except (TypeError, ValueError):
        raise ValueError("Amount must be a number, like 12.50.")
    if amt <= 0:
        raise ValueError("Amount must be greater than 0.")

    row = conn.execute("SELECT id FROM categories WHERE name = ?", (category,)).fetchone()
    if row is None:
        raise ValueError("Please choose a category.")

    conn.execute(
        "INSERT INTO expenses (date, description, amount, category_id) VALUES (?, ?, ?, ?)",
        (date, desc, amt, row[0]),
    )
    conn.commit()

def get_expenses(conn, category=None):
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

def total_by_category(conn):
    rows = conn.execute("""
        SELECT c.name, SUM(e.amount)
        FROM expenses e JOIN categories c ON e.category_id = c.id
        GROUP BY c.name ORDER BY SUM(e.amount) DESC
    """).fetchall()
    return {n: round(amt, 2) for n, amt in rows}
