import customtkinter as ctk
from theme import COLORS
from views import VIEWS

class Sidebar(ctk.CTkFrame):
    def __init__(self, master, on_navigate):
        super().__init__(master, fg_color=COLORS["bg_sidebar"], corner_radius=0)
        self.on_navigate = on_navigate
        
        ctk.CTkLabel(
            self, text="Gestion Commerciale",
            font=("Segoe UI", 18, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(pady=(20, 30))

        for name in VIEWS:
            btn = ctk.CTkButton(
                self, text=name,
                anchor="w", height=40,
                font=("Segoe UI", 14),
                fg_color="transparent",
                text_color=COLORS["text_primary"],
                hover_color=COLORS["accent_hover"],
                command=lambda n=name: self.on_navigate(n),
            )
            btn.pack(fill="x", padx=15, pady=5)