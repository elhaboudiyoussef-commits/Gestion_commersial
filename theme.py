import customtkinter as ctk

COLORS = {
    # Backgrounds
    "bg_main": "#F8FAFC",        # Very soft gray-blue (app background)
    "bg_sidebar": "#FFFFFF",     # Clean white (sidebar)
    "bg_card": "#FFFFFF",        # Pure white (cards and forms)
    "bg_row": "#F1F5F9",         # Soft light gray (list rows)
    "bg_row_hover": "#E2E8F0",   # Slightly darker gray (hover effect)
    
    # Accents (Primary brand color - Indigo)
    "accent": "#6366F1",         # Modern Indigo
    "accent_hover": "#4F46E5",   # Darker Indigo
    "text_on_accent": "#FFFFFF", # Text on colored buttons
    
    # Text Colors
    "text_primary": "#0F172A",   # Very dark slate (headings, main text)
    "text_secondary": "#64748B", # Cool gray (subtitles, hints)
    
    # Borders and Inputs
    "border": "#CBD5E1",         # Subtle border
    "input_bg": "#F8FAFC",       # Background for text inputs
    
    # Status Colors
    "danger": "#F43F5E",         # Modern Rose Red
    "success": "#10B981",        # Emerald Green
    "warning": "#F59E0B",        # Amber Orange
    "warning_hover": "#D97706",  # Darker Orange
}

def apply_theme():
    ctk.set_appearance_mode("Light")
    ctk.set_default_color_theme("blue") # Changed from green to blue for a cleaner base