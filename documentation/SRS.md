
# SOFTWARE REQUIREMENTS SPECIFICATION (SRS)

## Project Title
Attendance Management System

## Course
BBAT104 - Fundamentals of TQM

## Quality Goal
Q03 - Improve Usability

## 1. Introduction

The Attendance Management System is a desktop application
developed to manage student information and attendance records.

The system provides an easy-to-use interface for adding,
updating, deleting, searching and managing student attendance.

## 2. Project Objectives

- Reduce manual attendance work.
- Maintain accurate student records.
- Prevent duplicate attendance entries.
- Improve attendance management efficiency.
- Provide a user-friendly interface.
- Improve usability through quality features.

## 3. Scope of the Project

The application provides:
- Student Management.
- Attendance Management.
- Dashboard Overview.
- Dark Mode.
- Custom Color Themes.
- Search Filters.
- Calendar Date Picker.
- SQLite Database Management.

## 4. Functional Requirements

1. The system shall allow users to add student records.
2. The system shall allow users to view student records.
3. The system shall allow users to update student details.
4. The system shall allow users to delete student records.
5. The system shall allow users to mark attendance.
6. The system shall allow users to update attendance.
7. The system shall prevent duplicate attendance entries.
8. The system shall provide student search filters.
9. The system shall display dashboard statistics.
10. The system shall support Dark Mode and Custom Themes.
11. The system shall provide a calendar date picker.

## 5. Non-Functional Requirements

### Usability
The interface should be simple and easy to understand.

### Reliability
The system should save records correctly and handle errors.

### Performance
The system should respond quickly to user operations.

### Data Accuracy
Student and attendance information should be accurate.

### Maintainability
The code should be organized into separate modules.

## 6. Hardware Requirements

- Computer or laptop.
- Minimum 4 GB RAM.
- Keyboard and mouse.
- Sufficient storage space.

## 7. Software Requirements

- Operating System: Windows 10/11.
- Programming Language: Python 3.x.
- IDE: Visual Studio Code.
- GUI Library: CustomTkinter.
- Database: SQLite3.
- Data Analysis: Pandas.
- Visualization: Matplotlib and Seaborn.
- Calendar: tkcalendar.

## 8. Database Requirements

The system uses SQLite with two main tables:

### Students
- student_id
- roll_number
- name
- course
- semester
- created_at

### Attendance
- attendance_id
- student_id
- attendance_date
- status

## 9. Expected Outcome

The system provides a simple and efficient way to
manage student details and attendance records.
It improves usability, reduces manual work and
supports better data management.

## 10. Conclusion

The Attendance Management System demonstrates the
application of software development and Total Quality
Management principles to improve system usability,
accuracy and reliability.
