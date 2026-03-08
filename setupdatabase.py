import sqlite3
from passlib.hash import pbkdf2_sha256
# Initialize Connection to create tables
conn = sqlite3.connect("prefect_attendance.db")
cursor = conn.cursor()
cursor.execute("PRAGMA foreign_keys = ON")
# Create USERS table
cursor.execute("""CREATE TABLE IF NOT EXISTS users (
            userid INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            name TEXT,
            role TEXT)""")
# Create EXCUSE NOTES table
cursor.execute("""CREATE TABLE IF NOT EXISTS excusenotes (
            noteid INTEGER PRIMARY KEY AUTOINCREMENT,
            memberid INTEGER,
            reason TEXT,
            date TEXT,
            status TEXT DEFAULT 'pending',
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (memberid) REFERENCES users (userid) ON DELETE CASCADE)""")
# Create ATTENDANCE RECORDS table
cursor.execute("""CREATE TABLE IF NOT EXISTS attendancerecords (
            recordID INTEGER PRIMARY KEY AUTOINCREMENT,
            userid INTEGER,
            date TEXT,
            status TEXT,
            excusenoteid INTEGER,
            FOREIGN KEY (userid) REFERENCES users (userid) ON DELETE CASCADE,
            UNIQUE(userid, date))""")
# Create DUTY ASSIGNMENTS table
cursor.execute("""CREATE TABLE IF NOT EXISTS dutyassignments (
            dutyid INTEGER PRIMARY KEY AUTOINCREMENT,
            userid INTEGER,
            location TEXT,
            description TEXT,
            day INTEGER,
            FOREIGN KEY (userid) REFERENCES users (userid) ON DELETE CASCADE,
            UNIQUE(userid, day))""")

conn.commit()
# Insert Default admin User if it doesn't exist
cursor.execute("SELECT * FROM users WHERE username = 'admin'")
if not cursor.fetchone():
    hash = pbkdf2_sha256.hash("admin")
    cursor.execute("INSERT INTO users (username, password, name, role) VALUES (?, ?, ?, ?)",
                   ("admin", hash, "admin", "admin"))
# Insert Default member User ('user') if it doesn't exist
cursor.execute("SELECT * FROM users WHERE username = 'user'")
if not cursor.fetchone():
    hash = pbkdf2_sha256.hash("user")
    cursor.execute("INSERT INTO users (username, password, name, role) VALUES (?, ?, ?, ?)",
                   ("user", hash, "Bob", "member"))
    # Assign a default duty to the new member
    cursor.execute("SELECT userid FROM users WHERE username = 'user'")
    new_id = cursor.fetchone()[0]
    cursor.execute("""INSERT OR IGNORE INTO dutyassignments
                              (userid, location, description, day) VALUES (?, ?, ?, ?)""",
                   (new_id, "library", "library", 1))

conn.commit()
conn.close()
