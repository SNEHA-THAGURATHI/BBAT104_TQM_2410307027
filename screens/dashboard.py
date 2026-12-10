from components.theme_manager import load_theme, apply_app_theme
import customtkinter as ctk
from datetime import date
from database.db import get_connection
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from tkinter import filedialog

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import tkinter.messagebox as messagebox

class AttendanceApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        # Main window settings
        self.title("Attendance Management System")
        self.geometry("1100x650")
        self.minsize(850, 550)

        # Application theme
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        # Main layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self, width=220, corner_radius=0
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Sidebar title
        self.logo = ctk.CTkLabel(
            self.sidebar,
            text="ATTENDANCE\nMANAGEMENT",
            font=("Arial", 20, "bold")
        )
        self.logo.pack(pady=30, padx=10)

                # Navigation buttons
        self.create_nav_button("Dashboard", self.show_dashboard)

        self.create_nav_button(
            "Student Management",
            self.show_students
        )

        self.create_nav_button(
            "Attendance Management",
            self.show_attendance
        )

        self.create_nav_button(
            "Settings",
            self.show_settings
        )
        # Dark mode button
        self.theme_button = ctk.CTkButton(
            self.sidebar,
            text="Switch to Dark Mode",
            command=self.toggle_theme
        )
        self.theme_button.pack(
            side="bottom", padx=15, pady=25, fill="x"
        )

        # Main content area
        self.content = ctk.CTkScrollableFrame(
            self, corner_radius=0
)
        self.content.grid(
            row=0, column=1, sticky="nsew", padx=15, pady=15
        )

        self.show_dashboard()
        apply_app_theme(self, load_theme())
    def create_nav_button(self, text, command):

        button = ctk.CTkButton(
            self.sidebar,
            text=text,
            height=42,
            anchor="w",
            command=command
        )

        button.pack(
            padx=15, pady=8, fill="x"
        )

    
    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        self.clear_content()

        title = ctk.CTkLabel(
            self.content,
            text="Dashboard Overview",
            font=("Arial", 28, "bold")
        )
        title.pack(anchor="w", padx=25, pady=(30, 10))

        subtitle = ctk.CTkLabel(
            self.content,
            text="Welcome to your Attendance Management System",
            font=("Arial", 14)
        )
        subtitle.pack(anchor="w", padx=25, pady=5)

        # Get statistics from database
        with get_connection() as connection:

            total_students = connection.execute(
                "SELECT COUNT(*) FROM students"
            ).fetchone()[0]

            total_records = connection.execute(
                "SELECT COUNT(*) FROM attendance"
            ).fetchone()[0]
            present_records = connection.execute(
    """
                SELECT COUNT(*) FROM attendance
                WHERE status = 'Present'
    """
            ).fetchone()[0]

            attendance_percentage = (
                (present_records / total_records) * 100
                if total_records > 0 else 0
)
            status_counts = connection.execute("""
                SELECT status, COUNT(*)
                FROM attendance
                GROUP BY status
            """).fetchall()

            attendance_data = {
                "Present": 0,
                "Absent": 0,
                "Late": 0
}

            for status, count in status_counts:
                if status in attendance_data:
                    attendance_data[status] = count
            present_today = connection.execute(
                """
                SELECT COUNT(*) FROM attendance
                WHERE attendance_date = ?
                AND status = 'Present'
                """,
                (date.today().isoformat(),)
            ).fetchone()[0]

            absent_today = connection.execute(
                """
                SELECT COUNT(*) FROM attendance
                WHERE attendance_date = ?
                AND status = 'Absent'
                """,
                (date.today().isoformat(),)
            ).fetchone()[0]

        # Statistics section
        stats_frame = ctk.CTkFrame(
            self.content, fg_color="transparent"
        )
        stats_frame.pack(
            fill="x", padx=20, pady=8
)

        stats_frame.grid_columnconfigure(
            (0, 1, 2), weight=1
)

        self.create_stat_card(
            stats_frame, "Total Students",
            total_students, 0, 0
)

        self.create_stat_card(
            stats_frame, "Total Attendance Records",
            total_records, 0, 1
)

        self.create_stat_card(
            stats_frame, "Present Today",
            present_today, 0, 2
)

        self.create_stat_card(
            stats_frame, "Absent Today",
            absent_today, 1, 0
)

        self.create_stat_card(
            stats_frame, "Overall Attendance",
            f"{attendance_percentage:.2f}%", 1, 1
)
        # Date information
        today_label = ctk.CTkLabel(
            self.content,
            text=f"Today's Date: {date.today()}",
            font=("Arial", 16, "bold")
        )
        today_label.pack(anchor="w", padx=25, pady=10)
        self.create_attendance_chart(
            self.content, attendance_data
)
        self.create_student_attendance_report()
    def create_stat_card(
        self, parent, title, value, row, column
    ):

        card = ctk.CTkFrame(
            parent, corner_radius=12
        )
        card.grid(
            row=row, column=column,
            padx=10, pady=10, sticky="nsew"
        )

        heading = ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 15)
        )
        heading.pack(pady=(20, 8))

        number = ctk.CTkLabel(
            card,
            text=str(value),
            font=("Arial", 30, "bold")
        )
        number.pack(pady=(5, 20))
    def create_attendance_chart(self, parent, attendance_data):

        chart_frame = ctk.CTkFrame(parent)
        chart_frame.pack(
            fill="both", expand=True, padx=25, pady=10
)

        chart_title = ctk.CTkLabel(
            chart_frame,
            text="Attendance Distribution",
            font=("Arial", 20, "bold")
    )
        chart_title.pack(pady=10)

        labels = ["Present", "Absent", "Late"]

        values = [
            attendance_data["Present"],
            attendance_data["Absent"],
            attendance_data["Late"]
    ]

        if sum(values) == 0:
            no_data = ctk.CTkLabel(
                chart_frame,
                text="No attendance data available."
        )
            no_data.pack(pady=20)
            return

        figure, axis = plt.subplots(figsize=(7, 4), dpi=100)
        axis.pie(
            values,
            labels=labels,
            autopct="%1.1f%%",
            startangle=90
    )

        axis.set_title("Attendance Overview")

        figure.tight_layout()

        canvas = FigureCanvasTkAgg(
            figure,
            master=chart_frame
    )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both", expand=True
    )
    def show_placeholder(self, section):

        self.clear_content()

        heading = ctk.CTkLabel(
            self.content,
            text=section,
            font=("Arial", 28, "bold")
        )
        heading.pack(pady=50)

        message = ctk.CTkLabel(
            self.content,
            text="This screen will be developed in the next stage.",
            font=("Arial", 15)
        )
        message.pack(pady=10)
    def show_students(self):
        self.clear_content()

        from screens.student_screen import StudentScreen

        student_screen = StudentScreen(self.content)
        student_screen.pack(fill="both", expand=True)
    def show_attendance(self):
        self.clear_content()

        from screens.attendance_screen import AttendanceScreen

        AttendanceScreen(self.content)
    def show_settings(self):
        self.clear_content()

        from screens.settings_screen import SettingsScreen

        SettingsScreen(self.content)
    def toggle_theme(self):

        current_mode = ctk.get_appearance_mode()

        if current_mode == "Light":
            ctk.set_appearance_mode("Dark")
            self.theme_button.configure(
                text="Switch to Light Mode"
            )
        else:
            ctk.set_appearance_mode("Light")
            self.theme_button.configure(
                text="Switch to Dark Mode"
            )

    
    def create_student_attendance_report(self):

        report_frame = ctk.CTkFrame(self.content)
        report_frame.pack(
            fill="both", expand=True, padx=25, pady=15
        )

        heading = ctk.CTkLabel(
            report_frame,
            text="Individual Student Attendance Report",
            font=("Arial", 20, "bold")
        )
        heading.pack(anchor="w", padx=15, pady=15)

        export_frame = ctk.CTkFrame(
            report_frame,
            fg_color="transparent"
        )
        export_frame.pack(anchor="w", padx=15, pady=5)

        ctk.CTkButton(
            export_frame,
            text="Export Summary to Excel",
            command=self.export_student_summary_excel
        ).pack(side="left", padx=5)
        export_frame.pack(anchor="w", padx=15, pady=5)

        ctk.CTkButton(
            export_frame,
            text="Export Summary to Excel",
            command=self.export_student_summary_excel
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            export_frame,
            text="Export Summary to PDF",
            command=self.export_student_summary_pdf
        ).pack(side="left", padx=5)
        with get_connection() as connection:

            records = connection.execute("""
                SELECT
                    students.roll_number,
                    students.name,
                    COUNT(attendance.attendance_id),
                    SUM(
                        CASE
                            WHEN attendance.status = 'Present'
                            THEN 1 ELSE 0
                        END
                    )
                FROM students
                LEFT JOIN attendance
                    ON students.student_id = attendance.student_id
                GROUP BY students.student_id
                ORDER BY students.roll_number
            """).fetchall()

        table_frame = ctk.CTkScrollableFrame(
            report_frame,
            height=200
        )
        table_frame.pack(
            fill="both", expand=True, padx=10, pady=10
        )

        headers = [
            "Roll Number",
            "Student Name",
            "Total Records",
            "Present Days",
            "Attendance %",
            "Alert"
        ]

        for column, heading in enumerate(headers):
            ctk.CTkLabel(
                table_frame,
                text=heading,
                font=("Arial", 12, "bold")
            ).grid(
                row=0, column=column,
                padx=10, pady=10, sticky="w"
            )

        low_attendance_count = 0

        for row_index, record in enumerate(records, start=1):

            roll_number, name, total, present = record

            present = present or 0

            percentage = (
                (present / total) * 100
                if total > 0 else 0
            )

            if total == 0 or percentage < 75:
                alert = "Low Attendance"
                alert_color = "red"
                low_attendance_count += 1
            else:
                alert = "Good"
                alert_color = "green"

            values = [
                roll_number,
                name,
                total,
                present,
                f"{percentage:.2f}%"
            ]

            for column, value in enumerate(values):
                ctk.CTkLabel(
                    table_frame,
                    text=str(value),
                    font=("Arial", 12)
                ).grid(
                    row=row_index,
                    column=column,
                    padx=10, pady=8,
                    sticky="w"
                )

            ctk.CTkLabel(
                table_frame,
                text=alert,
                text_color=alert_color,
                font=("Arial", 12, "bold")
            ).grid(
                row=row_index,
                column=5,
                padx=10, pady=8
            )

        warning = ctk.CTkLabel(
            report_frame,
            text=f"Students with low attendance: {low_attendance_count}",
            font=("Arial", 14, "bold"),
            text_color="red"
        )
        warning.pack(anchor="w", padx=15, pady=10)
    
    def get_student_summary_data(self):

        with get_connection() as connection:

            records = connection.execute("""
                SELECT
                    students.roll_number,
                    students.name,
                    COUNT(attendance.attendance_id),
                    SUM(
                        CASE
                            WHEN attendance.status = 'Present'
                            THEN 1 ELSE 0
                        END
                    )
                FROM students
                LEFT JOIN attendance
                    ON students.student_id = attendance.student_id
                GROUP BY students.student_id
                ORDER BY students.roll_number
            """).fetchall()

        summary = []

        for roll_number, name, total, present in records:

            present = present or 0

            percentage = (
                (present / total) * 100
                if total > 0 else 0
            )

            status = (
                "Good"
                if total > 0 and percentage >= 75
                else "Low Attendance"
            )

            summary.append([
                roll_number,
                name,
                total,
                present,
                f"{percentage:.2f}%",
                status
            ])

        return summary
    
    def export_student_summary_excel(self):

        data = self.get_student_summary_data()

        if not data:
            messagebox.showwarning(
                "No Students",
                "No student records available to export."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Files", "*.xlsx")],
            title="Save Student Attendance Summary"
        )

        if not file_path:
            return

        try:
            df = pd.DataFrame(
                data,
                columns=[
                    "Roll Number",
                    "Student Name",
                    "Total Records",
                    "Present Days",
                    "Attendance %",
                    "Attendance Status"
                ]
            )

            df.to_excel(file_path, index=False)

            messagebox.showinfo(
                "Success",
                "Student attendance summary exported to Excel!"
            )

        except Exception as error:
            messagebox.showerror(
                "Export Failed",
                f"Could not export Excel file:\n{error}"
            )
    
    def export_student_summary_pdf(self):

        data = self.get_student_summary_data()

        if not data:
            messagebox.showwarning(
                "No Students",
                "No student records available to export."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            title="Save Student Attendance Summary"
        )

        if not file_path:
            return

        try:
            document = SimpleDocTemplate(
                file_path,
                pagesize=landscape(A4),
                rightMargin=25,
                leftMargin=25,
                topMargin=30,
                bottomMargin=30
            )

            styles = getSampleStyleSheet()
            elements = []

            elements.append(
                Paragraph(
                    "Student Attendance Summary",
                    styles["Title"]
                )
            )

            elements.append(Spacer(1, 0.2 * inch))

            table_data = [[
                "Roll Number",
                "Student Name",
                "Total Records",
                "Present Days",
                "Attendance %",
                "Attendance Status"
            ]]

            table_data.extend(data)

            report_table = Table(
                table_data,
                repeatRows=1,
                colWidths=[
                    1.1 * inch,
                    2 * inch,
                    1.2 * inch,
                    1.2 * inch,
                    1.2 * inch,
                    1.7 * inch
                ]
            )

            report_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.whitesmoke, colors.lightgrey]),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("PADDING", (0, 0), (-1, -1), 7)
            ]))

            elements.append(report_table)
            document.build(elements)

            messagebox.showinfo(
                "Success",
                "Student attendance summary exported to PDF!"
            )

        except Exception as error:
            messagebox.showerror(
                "Export Failed",
                f"Could not export PDF:\n{error}"
            )
