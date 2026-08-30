import sqlite3

DB = "expenses.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        category TEXT,
        amount REAL,
        note TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS budget (
        category TEXT PRIMARY KEY,
        limit_amount REAL
    )''')
    defaults = [("Food",2500),("Transport",800),("Entertainment",1000),
                ("Education",500),("Rent",2000),("Misc",700)]
    c.executemany("INSERT OR IGNORE INTO budget VALUES (?,?)", defaults)
    conn.commit()
    conn.close()

def add_transaction(date, category, amount, note=""):
    conn = sqlite3.connect(DB)
    conn.execute("INSERT INTO transactions (date,category,amount,note) VALUES (?,?,?,?)",
                 (date, category, amount, note))
    conn.commit()
    conn.close()

def get_all_transactions():
    conn = sqlite3.connect(DB)
    rows = conn.execute("SELECT * FROM transactions ORDER BY date DESC").fetchall()
    conn.close()
    return rows

def get_category_totals():
    conn = sqlite3.connect(DB)
    rows = conn.execute("SELECT category, SUM(amount) FROM transactions GROUP BY category").fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}

def get_budgets():
    conn = sqlite3.connect(DB)
    rows = conn.execute("SELECT * FROM budget").fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}
