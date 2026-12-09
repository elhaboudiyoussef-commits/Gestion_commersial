import customtkinter as ctk

COLORS = {
    "bg_main": "#f1f5f9",
    "bg_sidebar": "#cccccc",
    "bg_card": "#ffffff",
    "bg_row": "#e6f4f1",
    "bg_row_hover": "#d1ece6",
    "accent": "#0d9488",
    "accent_hover": "#0f766e",
    "text_primary": "#0f172a",
    "text_secondary": "#475569",
    "text_on_accent": "#ffffff",
    "border": "#cbd5e1",
    "input_bg": "#ffffff",
    "danger": "#dc2626",
    "success": "#16a34a",
    "warning": "#d97706",
    "warning_hover": "#d97706",
}


def apply_theme():
    ctk.set_appearance_mode("Light")
    ctk.set_default_color_theme("green")