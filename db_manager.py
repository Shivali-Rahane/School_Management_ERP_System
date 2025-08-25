import sqlite3

def create_users_table():
    conn = sqlite3.connect("school_erp.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)
    # Insert demo users
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('admin', 'admin123', 'Admin')")
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('teacher1', 'teach123', 'Teacher')")
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('student1', 'stud123', 'Student')")
    conn.commit()
    conn.close()

def validate_user(username, password, role):
    conn = sqlite3.connect("school_erp.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=? AND password=? AND role=?", (username, password, role))
    result = cursor.fetchone()
    conn.close()
    return result is not None
