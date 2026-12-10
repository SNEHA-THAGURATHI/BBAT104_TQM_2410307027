from datetime import date
import sqlite3

from database.db import get_connection


VALID_STATUSES = ["Present", "Absent", "Late"]


def mark_attendance(roll_number, attendance_date, status):
    """Mark attendance for a student."""

    if status not in VALID_STATUSES:
        print("Invalid status. Choose Present, Absent or Late.")
        return

    try:
        with get_connection() as connection:

            # Find student using roll number
            cursor = connection.execute("""
                SELECT student_id
                FROM students
                WHERE roll_number = ?
            """, (roll_number.strip(),))

            student = cursor.fetchone()

            if student is None:
                print("Student not found. Please check roll number.")
                return

            student_id = student[0]

            # Insert attendance
            connection.execute("""
                INSERT INTO attendance
                (student_id, attendance_date, status)
                VALUES (?, ?, ?)
            """, (student_id, attendance_date, status))

        print("Attendance marked successfully!")

    except sqlite3.IntegrityError:
        print("Attendance already exists for this student on this date.")


def view_attendance():
    """Display all attendance records."""

    with get_connection() as connection:

        cursor = connection.execute("""
            SELECT
                students.roll_number,
                students.name,
                attendance.attendance_date,
                attendance.status
            FROM attendance
            JOIN students
            ON attendance.student_id = students.student_id
            ORDER BY attendance.attendance_date DESC
        """)

        records = cursor.fetchall()

    if not records:
        print("No attendance records found.")
        return

    print("\n========== ATTENDANCE RECORDS ==========")

    for record in records:

        print(
            f"Roll No: {record[0]} | "
            f"Name: {record[1]} | "
            f"Date: {record[2]} | "
            f"Status: {record[3]}"
        )


def update_attendance(roll_number, attendance_date, new_status):
    """Update an existing attendance record."""

    if new_status not in VALID_STATUSES:
        print("Invalid attendance status.")
        return

    with get_connection() as connection:

        cursor = connection.execute("""
            UPDATE attendance
            SET status = ?
            WHERE student_id = (
                SELECT student_id
                FROM students
                WHERE roll_number = ?
            )
            AND attendance_date = ?
        """, (new_status, roll_number.strip(), attendance_date))

        if cursor.rowcount > 0:
            print("Attendance updated successfully!")
        else:
            print("Attendance record not found.")