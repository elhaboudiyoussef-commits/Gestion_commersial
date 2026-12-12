import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from models.vente import Vente
from theme import COLORS


class DashboardView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.vente_service = Vente()

        self._build_header()
        self._build_stats()
        self._build_charts()
        self._load_data()

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))
        ctk.CTkLabel(header, text="Tableau de Bord", font=("Segoe UI", 26, "bold"),
                     text_color=COLORS["text_primary"]).pack(anchor="w")

    def _build_stats(self):
        # Frame for top cards
        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.pack(fill="x", padx=30, pady=10)

        # Chiffre d'affaires Card
        self.card_ca = ctk.CTkFrame(self.cards_frame, fg_color=COLORS["bg_card"],
                                    corner_radius=15, height=100)
        self.card_ca.pack(side="left", fill="both", expand=True, padx=(0, 10))
        ctk.CTkLabel(self.card_ca, text="Chiffre d'Affaires (Payé)",
                     font=("Segoe UI", 14),
                     text_color=COLORS["text_secondary"]).pack(pady=(15, 5))
        self.lbl_ca_val = ctk.CTkLabel(self.card_ca, text="0.00 DH",
                                       font=("Segoe UI", 24, "bold"),
                                       text_color=COLORS["success"])
        self.lbl_ca_val.pack()

        # Marge Card
        self.card_marge = ctk.CTkFrame(self.cards_frame, fg_color=COLORS["bg_card"],
                                       corner_radius=15, height=100)
        self.card_marge.pack(side="left", fill="both", expand=True, padx=(10, 0))
        ctk.CTkLabel(self.card_marge, text="Marge Totale",
                     font=("Segoe UI", 14),
                     text_color=COLORS["text_secondary"]).pack(pady=(15, 5))
        self.lbl_marge_val = ctk.CTkLabel(self.card_marge, text="0.00 DH",
                                          font=("Segoe UI", 24, "bold"),
                                          text_color=COLORS["accent"])
        self.lbl_marge_val.pack()

    def _build_charts(self):
        self.charts_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.charts_frame.pack(fill="both", expand=True, padx=30, pady=(10, 30))

        # Bar Chart Frame (Top 5 Produits)
        self.bar_frame = ctk.CTkFrame(self.charts_frame, fg_color=COLORS["bg_card"],
                                      corner_radius=15)
        self.bar_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Pie Chart Frame (Répartition CA / Marge)
        self.pie_frame = ctk.CTkFrame(self.charts_frame, fg_color=COLORS["bg_card"],
                                      corner_radius=15)
        self.pie_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

    def _load_data(self):
        ca = self.vente_service.get_chiffre_affaires()
        marge = self.vente_service.marge_totale()
        top = self.vente_service.top_produits(5)

        self.lbl_ca_val.configure(text=f"{ca:,.2f} DH")
        self.lbl_marge_val.configure(text=f"{marge:,.2f} DH")

        self._draw_bar_chart(top)
        self._draw_pie_chart(ca, marge)

    def _draw_bar_chart(self, top_produits):
        # Clear previous chart
        for widget in self.bar_frame.winfo_children():
            widget.destroy()

        if not top_produits:
            ctk.CTkLabel(self.bar_frame, text="Aucune vente pour le graphique",
                         text_color=COLORS["text_secondary"]).pack(pady=50)
            return

        # Prepare Data
        noms = [p["designation"][:15] + "..." if len(p["designation"]) > 15
                else p["designation"] for p in top_produits]
        ventes = [p["total_vendus"] for p in top_produits]

        # Matplotlib Figure
        fig = Figure(figsize=(5, 4), dpi=100)
        fig.patch.set_facecolor(COLORS["bg_card"])
        ax = fig.add_subplot(111)

        bars = ax.bar(noms, ventes, color=COLORS["accent"])
        ax.set_title("Top 5 Produits Vendus", color=COLORS["text_primary"])
        ax.tick_params(axis='x', colors=COLORS["text_secondary"])
        ax.tick_params(axis='y', colors=COLORS["text_secondary"])

        # Add values on top of bars
        for bar in bars:
            yval = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, yval, int(yval),
                    ha='center', va='bottom', color=COLORS["text_primary"])

        fig.tight_layout()

        # Embed in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.bar_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def _draw_pie_chart(self, ca, marge):
        # Clear previous chart
        for widget in self.pie_frame.winfo_children():
            widget.destroy()

        if ca == 0 and marge == 0:
            ctk.CTkLabel(self.pie_frame, text="Aucune donnée",
                         text_color=COLORS["text_secondary"]).pack(pady=50)
            return

        # Prepare Data (Marge vs Coût d'achat)
        cout_achat = max(0, ca - marge)
        # FIX #2: clamp negative margin to 0 (matplotlib rejects negatives)
        sizes = [max(0, marge), cout_achat]
        # FIX #2: guard against an empty pie
        if sum(sizes) == 0:
            ctk.CTkLabel(self.pie_frame, text="Aucune donnée",
                         text_color=COLORS["text_secondary"]).pack(pady=50)
            return

        labels = ["Marge", "Coût d'achat"]
        colors_pie = [COLORS["success"], COLORS["danger"]]

        # Matplotlib Figure
        fig = Figure(figsize=(4, 4), dpi=100)
        fig.patch.set_facecolor(COLORS["bg_card"])
        ax = fig.add_subplot(111)

        ax.pie(sizes, labels=labels, colors=colors_pie, autopct='%1.1f%%',
               startangle=90, textprops={'color': COLORS["text_primary"]})
        ax.set_title("Répartition CA (Payé)", color=COLORS["text_primary"])

        fig.tight_layout()

        # Embed in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.pie_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)