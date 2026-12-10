
import customtkinter as ctk
import sqlite3
import tkinter.messagebox as messagebox
import pandas as pd
from tkinter import filedialog
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from datetime import date
from tkcalendar import DateEntry

from database.db import get_connection


class AttendanceScreen(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        self.pack(fill="both", expand=True, padx=15, pady=15)

        self.selected_date = date.today().isoformat()

        # Page title
        title = ctk.CTkLabel(
            self,
            text="Attendance Management",
            font=("Arial", 26, "bold")
        )
        title.pack(anchor="w", pady=15)

        # Attendance form
        form = ctk.CTkFrame(self)
        form.pack(fill="x", pady=10)

        ctk.CTkLabel(
            form, text="Select Student:",
            font=("Arial", 14)
        ).grid(row=0, column=0, padx=10, pady=15)

        self.student_var = ctk.StringVar()

        self.student_menu = ctk.CTkOptionMenu(
            form,
            variable=self.student_var,
            values=self.get_students()
        )
        self.student_menu.grid(
            row=0, column=1, padx=10, pady=15
        )

        ctk.CTkLabel(
            form, text="Attendance Date:",
            font=("Arial", 14)
        ).grid(row=1, column=0, padx=10, pady=15)

        self.date_picker = DateEntry(
            form,
            width=18,
            date_pattern="yyyy-mm-dd"
        )
        self.date_picker.grid(
            row=1, column=1, padx=10, pady=15
        )

        ctk.CTkLabel(
            form, text="Attendance Status:",
            font=("Arial", 14)
        ).grid(row=2, column=0, padx=10, pady=15)

        self.status_var = ctk.StringVar(value="Present")

        self.status_menu = ctk.CTkOptionMenu(
            form,
            variable=self.status_var,
            values=["Present", "Absent", "Late"]
        )
        self.status_menu.grid(
            row=2, column=1, padx=10, pady=15
        )

        # Buttons
        button_frame = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        button_frame.pack(pady=10)

        ctk.CTkButton(
            button_frame,
            text="Mark Attendance",
            command=self.mark_attendance
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            button_frame,
            text="Update Attendance",
            command=self.update_attendance
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            button_frame,
            text="Refresh Records",
            command=self.refresh_records
        ).pack(side="left", padx=8)
        ctk.CTkButton(
            button_frame,
            text="Export to Excel",
            command=self.export_to_excel
        ).pack(side="left", padx=8)
        ctk.CTkButton(
            button_frame,
            text="Export to PDF",
            command=self.export_to_pdf
        ).pack(side="left", padx=8)
        # Search
        self.search_var = ctk.StringVar()

        ctk.CTkEntry(
            self,
            placeholder_text="Search by roll number or name...",
            textvariable=self.search_var,
            width=300
        ).pack(anchor="w", pady=10)

        self.search_var.trace_add(
            "write",
            lambda *args: self.refresh_records()
        )

        # Records heading
        ctk.CTkLabel(
            self,
            text="Attendance Records",
            font=("Arial", 20, "bold")
        ).pack(anchor="w", pady=10)

        # Scrollable records area
        self.records_frame = ctk.CTkScrollableFrame(
            self,
            height=250
        )
        self.records_frame.pack(
            fill="both", expand=True, pady=10
        )

        self.refresh_records()

    def get_students(self):

        with get_connection() as connection:
            rows = connection.execute("""
                SELECT roll_number, name
                FROM students
                ORDER BY roll_number
            """).fetchall()

        self.student_details = {
            f"{row[0]} - {row[1]}": row[0]
            for row in rows
        }

        return list(self.student_details.keys()) or ["No students available"]

    def mark_attendance(self):

        selected = self.student_var.get()

        if selected not in self.student_details:
            messagebox.showerror(
                "Error", "Please add and select a student."
            )
            return

        roll_number = self.student_details[selected]
        attendance_date = self.date_picker.get_date().isoformat()
        status = self.status_var.get()

        try:
            with get_connection() as connection:

                student = connection.execute("""
                    SELECT student_id FROM students
                    WHERE roll_number = ?
                """, (roll_number,)).fetchone()

                connection.execute("""
                    INSERT INTO attendance
                    (student_id, attendance_date, status)
                    VALUES (?, ?, ?)
                """, (student[0], attendance_date, status))

            messagebox.showinfo(
                "Success", "Attendance marked successfully!"
            )

            self.refresh_records()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Attendance",
                "Attendance already exists for this student on this date."
            )

    def update_attendance(self):

        selected = self.student_var.get()

        if selected not in self.student_details:
            messagebox.showerror(
                "Error", "Please select a student."
            )
            return

        roll_number = self.student_details[selected]
        attendance_date = self.date_picker.get_date().isoformat()
        status = self.status_var.get()
        confirm = messagebox.askyesno(
            "Confirm Update",
            f"Are you sure you want to change attendance for {selected} "
            f"on {attendance_date} to {status}?"
)

        if not confirm:
            return
        with get_connection() as connection:

            cursor = connection.execute("""
                UPDATE attendance
                SET status = ?
                WHERE student_id = (
                    SELECT student_id FROM students
                    WHERE roll_number = ?
                )
                AND attendance_date = ?
            """, (status, roll_number, attendance_date))

            if cursor.rowcount > 0:
                messagebox.showinfo(
                    "Success", "Attendance updated successfully!"
                )
            else:
                messagebox.showwarning(
                    "Not Found",
                    "No attendance record exists for this student and date."
                )

        self.refresh_records()

    def refresh_records(self):

        for widget in self.records_frame.winfo_children():
            widget.destroy()

        search = self.search_var.get().strip()

        with get_connection() as connection:

            rows = connection.execute("""
                SELECT
                    students.roll_number,
                    students.name,
                    attendance.attendance_date,
                    attendance.status
                FROM attendance
                JOIN students
                    ON attendance.student_id = students.student_id
                WHERE students.roll_number LIKE ?
                   OR students.name LIKE ?
                ORDER BY attendance.attendance_date DESC
            """, (f"%{search}%", f"%{search}%")).fetchall()

        headers = [
            "Roll Number", "Student Name", "Date", "Status"
        ]

        for column, heading in enumerate(headers):
            ctk.CTkLabel(
                self.records_frame,
                text=heading,
                font=("Arial", 13, "bold")
            ).grid(
                row=0, column=column,
                padx=12, pady=10, sticky="w"
            )

        for row_index, record in enumerate(rows, start=1):

            for column, value in enumerate(record):

                ctk.CTkLabel(
                    self.records_frame,
                    text=str(value),
                    font=("Arial", 12)
                ).grid(
                    row=row_index,
                    column=column,
                    padx=12, pady=8,
                    sticky="w"
                )

        if not rows:
            ctk.CTkLabel(
                self.records_frame,
                text="No attendance records found."
            ).grid(row=1, column=0, padx=10, pady=15)

    def export_to_excel(self):

        search = self.search_var.get().strip()

        with get_connection() as connection:

            rows = connection.execute("""
                SELECT
                    students.roll_number AS Roll_Number,
                    students.name AS Student_Name,
                    attendance.attendance_date AS Date,
                    attendance.status AS Status
                FROM attendance
                JOIN students
                    ON attendance.student_id = students.student_id
                WHERE students.roll_number LIKE ?
                   OR students.name LIKE ?
                ORDER BY attendance.attendance_date DESC
            """, (f"%{search}%", f"%{search}%")).fetchall()

        if not rows:
            messagebox.showwarning(
                "No Records",
                "There are no attendance records to export."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Files", "*.xlsx")],
            title="Save Attendance Report"
        )

        if not file_path:
            return

        try:
            df = pd.DataFrame(
                rows,
                columns=[
                    "Roll Number",
                    "Student Name",
                    "Date",
                    "Status"
                ]
            )

            df.to_excel(file_path, index=False)

            messagebox.showinfo(
                "Export Successful",
                "Attendance report exported successfully!"
            )

        except Exception as error:
            messagebox.showerror(
                "Export Failed",
                f"Could not export report:\n{error}"
            )
    
    def export_to_pdf(self):

        search = self.search_var.get().strip()

        with get_connection() as connection:

            rows = connection.execute("""
                SELECT
                    students.roll_number,
                    students.name,
                    attendance.attendance_date,
                    attendance.status
                FROM attendance
                JOIN students
                    ON attendance.student_id = students.student_id
                WHERE students.roll_number LIKE ?
                   OR students.name LIKE ?
                ORDER BY attendance.attendance_date DESC
            """, (f"%{search}%", f"%{search}%")).fetchall()

        if not rows:
            messagebox.showwarning(
                "No Records",
                "There are no attendance records to export."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            title="Save Attendance Report"
        )

        if not file_path:
            return

        try:
            document = SimpleDocTemplate(
                file_path,
                pagesize=landscape(A4),
                rightMargin=30,
                leftMargin=30,
                topMargin=30,
                bottomMargin=30
            )

            styles = getSampleStyleSheet()
            elements = []

            title = Paragraph(
                "Attendance Management System",
                styles["Title"]
            )

            elements.append(title)
            elements.append(Spacer(1, 0.2 * inch))

            subtitle = Paragraph(
                "Student Attendance Report",
                styles["Heading2"]
            )

            elements.append(subtitle)
            elements.append(Spacer(1, 0.2 * inch))

            table_data = [
                ["Roll Number", "Student Name", "Date", "Status"]
            ]

            for record in rows:
                table_data.append(list(record))

            report_table = Table(
                table_data,
                repeatRows=1,
                colWidths=[1.5 * inch, 3 * inch, 2 * inch, 2 * inch]
            )

            report_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.whitesmoke, colors.lightgrey]),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]))

            elements.append(report_table)

            document.build(elements)

            messagebox.showinfo(
                "Export Successful",
                "PDF attendance report exported successfully!"
            )

        except Exception as error:
            messagebox.showerror(
                "Export Failed",
                f"Could not export PDF:\n{error}"
            )
