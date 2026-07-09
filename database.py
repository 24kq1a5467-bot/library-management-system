import sqlite3

# Connect Database
conn = sqlite3.connect("library.db")
cursor = conn.cursor()

# ==========================
# BOOKS TABLE
# ==========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS books(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT UNIQUE,
    title TEXT,
    author TEXT,
    status TEXT
)
""")

# ==========================
# STUDENTS TABLE
# ==========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT UNIQUE,
    name TEXT,
    department TEXT,
    year TEXT
)
""")

# ==========================
# ADMIN TABLE
# ==========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS admin(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# Insert default admin
cursor.execute("""
INSERT OR IGNORE INTO admin(username, password)
VALUES ('admin', 'admin123')
""")

# ==========================
# ISSUE HISTORY TABLE
# ==========================
cursor.execute("""
CREATE TABLE IF NOT EXISTS issue_history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT,
    book_id TEXT,
    issue_date TEXT,
    due_date TEXT,
    return_date TEXT,
    fine INTEGER DEFAULT 0,
    paid_status TEXT DEFAULT 'Unpaid'
)
""")

conn.commit()
conn.close()

print("Database Created Successfully!")