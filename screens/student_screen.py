
import customtkinter as ctk
import sqlite3
import tkinter.messagebox as messagebox

from database.db import get_connection


class StudentScreen(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        self.selected_student_id = None

        self.pack(fill="both", expand=True)

        self.create_widgets()
        self.refresh_students()

    def create_widgets(self):

        # Page heading
        title = ctk.CTkLabel(
            self,
            text="Student Management",
            font=("Arial", 26, "bold")
        )
        title.pack(anchor="w", padx=20, pady=(20, 5))

        subtitle = ctk.CTkLabel(
            self,
            text="Add, view, update and delete student records"
        )
        subtitle.pack(anchor="w", padx=20, pady=(0, 15))

        # Student form
        form = ctk.CTkFrame(self)
        form.pack(fill="x", padx=20, pady=10)

        self.roll_entry = ctk.CTkEntry(
            form, placeholder_text="Roll Number"
        )
        self.roll_entry.grid(
            row=0, column=0, padx=10, pady=12, sticky="ew"
        )

        self.name_entry = ctk.CTkEntry(
            form, placeholder_text="Student Name"
        )
        self.name_entry.grid(
            row=0, column=1, padx=10, pady=12, sticky="ew"
        )

        self.course_entry = ctk.CTkEntry(
            form, placeholder_text="Course"
        )
        self.course_entry.grid(
            row=1, column=0, padx=10, pady=12, sticky="ew"
        )

        self.semester_entry = ctk.CTkEntry(
            form, placeholder_text="Semester"
        )
        self.semester_entry.grid(
            row=1, column=1, padx=10, pady=12, sticky="ew"
        )

        form.grid_columnconfigure((0, 1), weight=1)

        # Action buttons
        buttons = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        buttons.pack(fill="x", padx=20, pady=5)

        ctk.CTkButton(
            buttons,
            text="Add Student",
            command=self.add_student
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="Update Student",
            command=self.update_student
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="Delete Student",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.delete_student
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="Clear Form",
            fg_color="gray",
            command=self.clear_form
        ).pack(side="left", padx=5)

        
        # Search and Filter section
        search_frame = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        search_frame.pack(
            fill="x", padx=20, pady=10
        )

        self.filter_var = ctk.StringVar(
            value="All Fields"
        )

        self.filter_menu = ctk.CTkOptionMenu(
            search_frame,
            variable=self.filter_var,
            values=[
                "All Fields",
                "Roll Number",
                "Student Name",
                "Course",
                "Semester"
            ],
            command=lambda choice: self.refresh_students()
        )
        self.filter_menu.pack(
            side="left", padx=(0, 10)
        )

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Enter search keyword..."
        )
        self.search_entry.pack(
            side="left", fill="x", expand=True
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.refresh_students()
        )


        # Student table heading
        table_title = ctk.CTkLabel(
            self,
            text="Student Records  (Select a row to edit)",
            font=("Arial", 17, "bold")
        )
        table_title.pack(anchor="w", padx=20, pady=5)

        self.table = ctk.CTkScrollableFrame(self)
        self.table.pack(
            fill="both", expand=True, padx=20, pady=10
        )

    def add_student(self):

        roll = self.roll_entry.get().strip()
        name = self.name_entry.get().strip()
        course = self.course_entry.get().strip()
        semester = self.semester_entry.get().strip()

        if not all([roll, name, course, semester]):
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all student details."
            )
            return

        try:
            semester_number = int(semester)

            if semester_number < 1:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Semester",
                "Please enter a valid positive semester number."
            )
            return

        try:
            with get_connection() as connection:

                connection.execute("""
                    INSERT INTO students
                    (roll_number, name, course, semester)
                    VALUES (?, ?, ?, ?)
                """, (roll, name, course, semester_number))

            messagebox.showinfo(
                "Success", "Student added successfully!"
            )

            self.clear_form()
            self.refresh_students()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Roll Number",
                "This roll number already exists."
            )

    def refresh_students(self):

        for widget in self.table.winfo_children():
            widget.destroy()

        
        search = self.search_entry.get().strip()
        selected_filter = self.filter_var.get()

        query = """
            SELECT student_id, roll_number, name, course, semester
            FROM students
        """

        if selected_filter == "Roll Number":
            query += " WHERE roll_number LIKE ?"
            parameters = (f"%{search}%",)

        elif selected_filter == "Student Name":
            query += " WHERE name LIKE ?"
            parameters = (f"%{search}%",)

        elif selected_filter == "Course":
            query += " WHERE course LIKE ?"
            parameters = (f"%{search}%",)

        elif selected_filter == "Semester":
            query += " WHERE CAST(semester AS TEXT) LIKE ?"
            parameters = (f"%{search}%",)

        else:
            query += """
                WHERE roll_number LIKE ?
                OR name LIKE ?
                OR course LIKE ?
                OR CAST(semester AS TEXT) LIKE ?
            """
            parameters = (
                f"%{search}%",
                f"%{search}%",
                f"%{search}%",
                f"%{search}%"
            )

        query += " ORDER BY student_id DESC"

        with get_connection() as connection:
            cursor = connection.execute(query, parameters)
            students = cursor.fetchall()


        # Table headings
        headers = [
            "Roll Number", "Name", "Course", "Semester", "Action"
        ]

        for column, heading in enumerate(headers):

            label = ctk.CTkLabel(
                self.table,
                text=heading,
                font=("Arial", 13, "bold")
            )

            label.grid(
                row=0, column=column,
                padx=8, pady=10, sticky="ew"
            )

        if not students:

            ctk.CTkLabel(
                self.table,
                text="No student records found."
            ).grid(row=1, column=0, padx=10, pady=15)

            return

        # Display student records
        for row_number, student in enumerate(students, start=1):

            student_id, roll, name, course, semester = student

            values = [roll, name, course, str(semester)]

            for column, value in enumerate(values):

                label = ctk.CTkLabel(
                    self.table,
                    text=value
                )

                label.grid(
                    row=row_number,
                    column=column,
                    padx=8,
                    pady=8,
                    sticky="ew"
                )

            select_button = ctk.CTkButton(
                self.table,
                text="Select",
                width=75,
                command=lambda s=student: self.select_student(s)
            )

            select_button.grid(
                row=row_number,
                column=4,
                padx=5,
                pady=5
            )

    def select_student(self, student):

        self.selected_student_id = student[0]

        self.roll_entry.delete(0, "end")
        self.roll_entry.insert(0, student[1])

        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, student[2])

        self.course_entry.delete(0, "end")
        self.course_entry.insert(0, student[3])

        self.semester_entry.delete(0, "end")
        self.semester_entry.insert(0, str(student[4]))

    def update_student(self):

        if self.selected_student_id is None:
            messagebox.showwarning(
                "Select Student",
                "Please select a student from the table first."
            )
            return

        name = self.name_entry.get().strip()
        course = self.course_entry.get().strip()
        semester = self.semester_entry.get().strip()

        if not name or not course or not semester:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all fields."
            )
            return

        try:
            semester_number = int(semester)

            if semester_number < 1:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Semester",
                "Enter a valid positive semester number."
            )
            return

        with get_connection() as connection:

            connection.execute("""
                UPDATE students
                SET name = ?, course = ?, semester = ?
                WHERE student_id = ?
            """, (
                name,
                course,
                semester_number,
                self.selected_student_id
            ))

        messagebox.showinfo(
            "Success", "Student updated successfully!"
        )

        self.clear_form()
        self.refresh_students()

    def delete_student(self):

        if self.selected_student_id is None:
            messagebox.showwarning(
                "Select Student",
                "Please select a student from the table first."
            )
            return

        student_name = self.name_entry.get().strip()

        confirm = messagebox.askyesno(
            "Confirm Delete",
             f"Are you sure you want to delete {student_name}?"
)

        if not confirm:
            return

        try:
            with get_connection() as connection:

                connection.execute("""
                    DELETE FROM students
                    WHERE student_id = ?
                """, (self.selected_student_id,))

            messagebox.showinfo(
                "Success", "Student deleted successfully!"
            )

            self.clear_form()
            self.refresh_students()

        except sqlite3.IntegrityError:
            messagebox.showwarning(
                "Deletion Not Allowed",
                "This student has attendance records and cannot be deleted.\n\n"
                "Please manage the attendance records before deleting this student."
)

    def clear_form(self):

        self.selected_student_id = None

        self.roll_entry.delete(0, "end")
        self.name_entry.delete(0, "end")
        self.course_entry.delete(0, "end")
        self.semester_entry.delete(0, "end")
