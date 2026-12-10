from database.db import initialize_database
from screens.dashboard import AttendanceApp

if __name__ == "__main__":
    initialize_database()
    app = AttendanceApp()
    app.mainloop()