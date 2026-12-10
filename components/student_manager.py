from database.db import get_connection


def add_student(roll_number, name, course, semester):
    """Add a new student."""

    if not roll_number.strip() or not name.strip():
        print("Roll number and name are required.")
        return

    try:
        with get_connection() as connection:
            connection.execute("""
                INSERT INTO students
                (roll_number, name, course, semester)
                VALUES (?, ?, ?, ?)
            """, (roll_number.strip(), name.strip(),
                  course.strip(), semester))

        print("Student added successfully!")

    except Exception as error:
        print("Error adding student:", error)


def view_students():
    """Display all students."""

    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT student_id, roll_number, name, course, semester
            FROM students
            ORDER BY student_id
        """)

        students = cursor.fetchall()

    if not students:
        print("No student records found.")
        return

    print("\n========== STUDENT RECORDS ==========")

    for student in students:
        print(
            f"ID: {student[0]} | "
            f"Roll No: {student[1]} | "
            f"Name: {student[2]} | "
            f"Course: {student[3]} | "
            f"Semester: {student[4]}"
        )


def update_student(roll_number, name, course, semester):
    """Update an existing student's details."""

    with get_connection() as connection:
        cursor = connection.execute("""
            UPDATE students
            SET name = ?, course = ?, semester = ?
            WHERE roll_number = ?
        """, (name.strip(), course.strip(),
              semester, roll_number.strip()))

        if cursor.rowcount > 0:
            print("Student updated successfully!")
        else:
            print("Student not found.")


def delete_student(roll_number):
    """Delete a student using their roll number."""

    try:
        with get_connection() as connection:
            cursor = connection.execute("""
                DELETE FROM students
                WHERE roll_number = ?
            """, (roll_number.strip(),))

            if cursor.rowcount > 0:
                print("Student deleted successfully!")
            else:
                print("Student not found.")

    except Exception:
        print(
            "Cannot delete this student because attendance "
            "records may already exist."
        )