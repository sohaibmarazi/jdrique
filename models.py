import sqlite3
from passlib.hash import pbkdf2_sha256

conn = sqlite3.connect("prefect_attendance.db")
cursor = conn.cursor()
row_id_to_delete = 2
cursor.execute("DELETE FROM excusenotes WHERE memberid = ?", (row_id_to_delete,))
conn.close()


class DatabaseManager:
    # Verifies user credentials against the database
    def authuser(self, username, password):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()

        cursor.execute("SELECT userid, password, name, role FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user:
            if pbkdf2_sha256.verify(password, user[1]):
                return user[0], user[2], user[3]
        return None
    # Register a new user to the database
    def adduser(self, username, password, name, role):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        hash = pbkdf2_sha256.hash(password)
        try:
            cursor.execute("INSERT INTO users (username, password, name, role) VALUES (?, ?, ?, ?)",
                           (username, hash, name, role))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    # Delete a user from the database
    def deleteuser(self, userid):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.execute("DELETE FROM users WHERE userid = ?", (userid,))
        conn.commit()
        conn.close()
        return True
    # Retrieves a list of all registered users
    def getallusers(self):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("SELECT userid, username, name, role FROM users ORDER BY name")
        data = cursor.fetchall()
        conn.close()
        return data
    # getter function to get a specific username using their ID
    def getusername(self, userid):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM users WHERE userid = ?", (userid,))
        data = cursor.fetchone()
        conn.close()
        if data:
            return data[0]
        else:
            return "Unknown"
    # Fetches the assigned duty for specific user on specific date
    def getdutyfordate(self, userid, date):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        day = date.weekday()
        cursor.execute("SELECT location, description FROM dutyassignments WHERE userid = ? AND day = ?",
                       (userid, day))
        data = cursor.fetchone()
        conn.close()
        return data
    # Assigns new duty to user for specific day of the week
    def addduty(self, userid, location, description, day):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO dutyassignments (userid, location, description, day) VALUES (?, ?, ?, ?)",
                (userid, location, description, day))
            conn.commit()
            conn.close()
            return True
        except:
            conn.close()
            return False
    # Retrieves all current duty assignments
    def getallduties(self):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("""SELECT d.dutyid, u.name, d.location, d.description, d.day 
                          FROM dutyassignments d 
                          JOIN users u ON d.userid = u.userid 
                          ORDER BY d.day""")
        data = cursor.fetchall()
        conn.close()
        return data
    # Deletes a specific duty
    def deleteduty(self, dutyid):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM dutyassignments WHERE dutyid = ?", (dutyid,))
        conn.commit()
        conn.close()
        return True
    # Marks a user for specific date
    def markattendance(self, userid, date, status):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO attendancerecords (userid, date, status) VALUES (?, ?, ?)",
                       (userid, date, status))
        conn.commit()
        conn.close()
        return True
    # Checks if user has already marked attendance for date
    def checkattendanceexists(self, userid, date):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM attendancerecords WHERE userid = ? AND date = ?", (userid, date))
        data = cursor.fetchone()
        conn.close()
        if data:
            return True
        else:
            return False
    # Retrieves the attendance history for user
    def getuserhistory(self, userid):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ar.date, ar.status, en.status 
            FROM attendancerecords ar 
            LEFT JOIN excusenotes en ON ar.userid = en.memberid AND ar.date = en.date
            WHERE ar.userid = ? 
            ORDER BY ar.date DESC
        """, (userid,))
        data = cursor.fetchall()
        conn.close()
        return data
    # Retrieves all attendance records
    def getallattendancerecords(self):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("""SELECT u.name, ar.date, ar.status, en.reason 
                          FROM attendancerecords ar 
                          JOIN users u ON ar.userid = u.userid 
                          LEFT JOIN excusenotes en ON ar.excusenoteid = en.noteid 
                          ORDER BY ar.date DESC""")
        data = cursor.fetchall()
        conn.close()
        return data
    # Submits a new excuse note
    def submitexcusenote(self, userid, date, reason):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()

        cursor.execute("SELECT noteid FROM excusenotes WHERE memberid = ? AND date = ?", (userid, date))
        if cursor.fetchone():
            conn.close()
            return False

        cursor.execute("INSERT INTO excusenotes (memberid, date, reason) VALUES (?, ?, ?)",
                       (userid, date, reason))
        conn.commit()
        conn.close()
        return True
    # Fetches excuse notes that have not been approved/rejected
    def getpendingexcuses(self):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("SELECT noteid, memberid, reason, date FROM excusenotes WHERE status = 'pending'")
        data = cursor.fetchall()
        conn.close()
        return data
    # Fetches the full history of excuse notes
    def getallexcusenotes(self):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("""
            SELECT en.noteid, u.name, en.date, en.reason, en.status, en.timestamp 
            FROM excusenotes en
            JOIN users u ON en.memberid = u.userid
            ORDER BY en.date DESC
        """)
        data = cursor.fetchall()
        conn.close()
        return data
    # Admin action to update the status of an excuse note
    def acceptnote(self, note_id, status):
        conn = sqlite3.connect("prefect_attendance.db")
        cursor = conn.cursor()
        cursor.execute("UPDATE excusenotes SET status = ? WHERE noteid = ?", (status, note_id))
        conn.commit()
        conn.close()
        return True
