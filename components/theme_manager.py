
import customtkinter as ctk
import json
from pathlib import Path

SETTINGS_FILE = (
    Path(__file__).resolve().parent.parent / "theme_settings.json"
)

THEMES = {
    "Blue": {
        "primary": "#2563EB",
        "hover": "#1D4ED8",
        "background": "#EFF6FF",
        "text": "#1E3A8A"
    },
    "Green": {
        "primary": "#16A34A",
        "hover": "#15803D",
        "background": "#F0FDF4",
        "text": "#14532D"
    },
    "Purple": {
        "primary": "#9333EA",
        "hover": "#7E22CE",
        "background": "#FAF5FF",
        "text": "#581C87"
    },
    "Orange": {
        "primary": "#EA580C",
        "hover": "#C2410C",
        "background": "#FFF7ED",
        "text": "#9A3412"
    }
}


def load_theme():
    try:
        with open(SETTINGS_FILE, "r") as file:
            settings = json.load(file)
            return settings.get("theme", "Blue")
    except (FileNotFoundError, json.JSONDecodeError):
        return "Blue"


def save_theme(theme_name):
    with open(SETTINGS_FILE, "w") as file:
        json.dump({"theme": theme_name}, file)


def get_theme_colors(theme_name):
    return THEMES.get(theme_name, THEMES["Blue"])

def apply_app_theme(root, theme_name):
    colors = get_theme_colors(theme_name)

    def update_widgets(widget):
        try:
            if isinstance(widget, ctk.CTkButton):
                widget.configure(
                    fg_color=colors["primary"],
                    hover_color=colors["hover"],
                    text_color=("#FFFFFF", "#FFFFFF")
                )

            elif isinstance(widget, ctk.CTkFrame):
                widget.configure(
                    fg_color=(colors["background"], "#1F2937")
                )

            elif isinstance(widget, ctk.CTkLabel):
                widget.configure(
                    text_color=(colors["text"], "#F9FAFB")
                )

        except Exception:
            pass

        for child in widget.winfo_children():
            update_widgets(child)

    update_widgets(root)