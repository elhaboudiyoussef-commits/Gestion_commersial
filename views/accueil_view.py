import customtkinter as ctk
from theme import COLORS

class AccueilView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        ctk.CTkLabel(
            self, text="Bienvenue au Tableau de Bord",
            font=("Segoe UI", 26, "bold"), text_color=COLORS["text_primary"]
        ).pack(pady=(100, 20))

        ctk.CTkLabel(
            self, text="Utilisez le menu à gauche pour naviguer.",
            font=("Segoe UI", 14), text_color=COLORS["text_secondary"]
        ).pack()