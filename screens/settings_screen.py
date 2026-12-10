from components.theme_manager import (
    THEMES,
    load_theme,
    save_theme,
    apply_app_theme
)
import customtkinter as ctk
import tkinter.messagebox as messagebox


class SettingsScreen(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        self.pack(fill="both", expand=True, padx=20, pady=20)

        # Page heading
        title = ctk.CTkLabel(
            self,
            text="Application Settings",
            font=("Arial", 28, "bold")
        )
        title.pack(anchor="w", pady=(10, 25))

        # Theme section
        theme_frame = ctk.CTkFrame(self)
        theme_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(
            theme_frame,
            text="Custom Color Themes",
            font=("Arial", 20, "bold")
        ).pack(anchor="w", padx=20, pady=15)

        ctk.CTkLabel(
            theme_frame,
            text="Choose your preferred application color:",
            font=("Arial", 14)
        ).pack(anchor="w", padx=20, pady=5)

        self.theme_var = ctk.StringVar(value=load_theme())

        self.theme_menu = ctk.CTkOptionMenu(
            theme_frame,
            variable=self.theme_var,
            values=list(THEMES.keys())
        )
        self.theme_menu.pack(
            anchor="w", padx=20, pady=15
        )

        ctk.CTkButton(
            theme_frame,
            text="Apply Theme",
            command=self.apply_theme
        ).pack(anchor="w", padx=20, pady=15)

        # Appearance section
        appearance_frame = ctk.CTkFrame(self)
        appearance_frame.pack(fill="x", pady=15)

        ctk.CTkLabel(
            appearance_frame,
            text="Appearance Mode",
            font=("Arial", 20, "bold")
        ).pack(anchor="w", padx=20, pady=15)

        self.appearance_var = ctk.StringVar(
            value=ctk.get_appearance_mode().lower()
        )

        self.appearance_menu = ctk.CTkOptionMenu(
            appearance_frame,
            variable=self.appearance_var,
            values=["light", "dark", "system"]
        )
        self.appearance_menu.pack(
            anchor="w", padx=20, pady=10
        )

        ctk.CTkButton(
            appearance_frame,
            text="Apply Appearance",
            command=self.apply_appearance
        ).pack(anchor="w", padx=20, pady=15)

        # Information section
        info_frame = ctk.CTkFrame(self)
        info_frame.pack(fill="x", pady=15)

        ctk.CTkLabel(
            info_frame,
            text="About Application",
            font=("Arial", 18, "bold")
        ).pack(anchor="w", padx=20, pady=10)

        ctk.CTkLabel(
            info_frame,
            text="Attendance Management System\n"
                 "Course: BBAT104 - Fundamentals of TQM\n"
                 "Quality Goal: Q03 - Improve Usability",
            justify="left",
            font=("Arial", 13)
        ).pack(anchor="w", padx=20, pady=10)

    
    def apply_theme(self):

        selected_theme = self.theme_var.get()

        save_theme(selected_theme)

        apply_app_theme(
            self.winfo_toplevel(),
            selected_theme
        )

        messagebox.showinfo(
            "Success",
            f"{selected_theme} theme applied and saved successfully!"
        )


    def apply_appearance(self):

        selected_mode = self.appearance_var.get()

        ctk.set_appearance_mode(selected_mode)

        messagebox.showinfo(
            "Appearance Updated",
            "Appearance mode updated successfully!"
        )
