import customtkinter as ctk
from tkinter import messagebox
from models.stock import Stock
from models.produit import Produit
from theme import COLORS


class StockView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.stock_service = Stock()
        self.pro_service = Produit()

        self._build_header()
        self._build_form()
        self._build_alerts()
        self._build_history()
        self._load_data()

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))
        ctk.CTkLabel(header, text="Gestion du Stock", font=("Segoe UI", 26, "bold"), text_color=COLORS["text_primary"]).pack(anchor="w")

    def _build_form(self):
        form = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=15)
        form.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(form, text="Produit:", text_color=COLORS["text_primary"]).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.combo_produit = ctk.CTkComboBox(form, width=250)
        self.combo_produit.grid(row=0, column=1, padx=5, pady=10)

        ctk.CTkLabel(form, text="Quantité:", text_color=COLORS["text_primary"]).grid(row=0, column=2, padx=10, pady=10, sticky="w")
        self.entry_quantite = ctk.CTkEntry(form, width=120)
        self.entry_quantite.grid(row=0, column=3, padx=5, pady=10)

        ctk.CTkLabel(form, text="Motif:", text_color=COLORS["text_primary"]).grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.entry_motif = ctk.CTkEntry(form, width=250)
        self.entry_motif.grid(row=1, column=1, padx=5, pady=10)

        self.btn_entree = ctk.CTkButton(form, text="Entrée", width=120, command=self._entree, fg_color=COLORS["success"], hover_color="#15803d")
        self.btn_entree.grid(row=1, column=2, padx=10, pady=10)

        self.btn_sortie = ctk.CTkButton(form, text="Sortie", width=120, command=self._sortie, fg_color=COLORS["danger"], hover_color="#b91c1c")
        self.btn_sortie.grid(row=1, column=3, padx=10, pady=10)

    def _build_alerts(self):
        ctk.CTkLabel(self, text="⚠ Alertes (Stock sous seuil)", font=("Segoe UI", 16, "bold"), text_color=COLORS["text_primary"]).pack(anchor="w", padx=30, pady=(15, 5))
        self.alerts_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg_card"], height=120)
        self.alerts_frame.pack(fill="x", padx=30, pady=(0, 10))

    def _build_history(self):
        ctk.CTkLabel(self, text="📜 Historique des mouvements", font=("Segoe UI", 16, "bold"), text_color=COLORS["text_primary"]).pack(anchor="w", padx=30, pady=(10, 5))
        self.history_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg_card"])
        self.history_frame.pack(fill="both", expand=True, padx=30, pady=(0, 30))

    def _load_data(self):
        produits = self.pro_service.get_all() or []
        self.pro_map = {f"{p['reference']} - {p['designation']}": p["id_produit"] for p in produits}
        names = list(self.pro_map.keys())
        
        if names:
            self.combo_produit.configure(values=names)
            self.combo_produit.set(names[0])
        else:
            self.combo_produit.configure(values=["Aucun produit"])
            self.combo_produit.set("Aucun produit")

        self._load_alerts()
        self._load_history()

    def _load_alerts(self):
        for w in self.alerts_frame.winfo_children(): w.destroy()
        alertes = self.stock_service.get_alertes() or []
        
        if not alertes:
            ctk.CTkLabel(self.alerts_frame, text="✅ Aucune alerte", text_color=COLORS["text_secondary"]).pack(pady=10)
            return

        for a in alertes:
            row = ctk.CTkFrame(self.alerts_frame, fg_color=COLORS["bg_row"], corner_radius=8)
            row.pack(fill="x", padx=5, pady=3)
            ctk.CTkLabel(row, text=a["reference"], width=100, anchor="w", font=("Segoe UI", 12, "bold"), text_color=COLORS["text_primary"]).pack(side="left", padx=10, pady=6)
            ctk.CTkLabel(row, text=a["designation"], width=250, anchor="w", font=("Segoe UI", 12), text_color=COLORS["text_primary"]).pack(side="left", padx=10, pady=6)
            ctk.CTkLabel(row, text=f"Stock: {a['quantite_stock']} / Seuil: {a['seuil_alerte']}", width=200, anchor="w", font=("Segoe UI", 12, "bold"), text_color=COLORS["danger"]).pack(side="left", padx=10, pady=6)

    def _load_history(self):
        for w in self.history_frame.winfo_children(): w.destroy()
        mouvements = self.stock_service.get_mouvements(100) or []
        
        if not mouvements:
            ctk.CTkLabel(self.history_frame, text="Aucun mouvement", text_color=COLORS["text_secondary"]).pack(pady=20)
            return

        for m in mouvements:
            row = ctk.CTkFrame(self.history_frame, fg_color=COLORS["bg_row"], corner_radius=8)
            row.pack(fill="x", padx=5, pady=3)

            color = COLORS["success"] if m["type_mouvement"] == "entree" else COLORS["danger"]
            symbol = "▲" if m["type_mouvement"] == "entree" else "▼"

            ctk.CTkLabel(row, text=str(m["date_mouvement"]), width=150, anchor="w", font=("Segoe UI", 11), text_color=COLORS["text_secondary"]).pack(side="left", padx=10, pady=6)
            ctk.CTkLabel(row, text=m["designation"], width=200, anchor="w", font=("Segoe UI", 12, "bold"), text_color=COLORS["text_primary"]).pack(side="left", padx=10, pady=6)
            ctk.CTkLabel(row, text=f"{symbol} {m['quantite']}", width=80, anchor="w", font=("Segoe UI", 12, "bold"), text_color=color).pack(side="left", padx=10, pady=6)
            ctk.CTkLabel(row, text=m["motif"] or "-", width=200, anchor="w", font=("Segoe UI", 11), text_color=COLORS["text_secondary"]).pack(side="left", padx=10, pady=6)

    def _get_form_values(self):
        produit_name = self.combo_produit.get()
        id_produit = self.pro_map.get(produit_name)
        if id_produit is None:
            messagebox.showwarning("Attention", "Sélectionnez un produit.")
            return None, None, None

        try:
            quantite = int(self.entry_quantite.get().strip())
            if quantite <= 0: raise ValueError
        except ValueError:
            messagebox.showwarning("Attention", "Quantité invalide.")
            return None, None, None

        motif = self.entry_motif.get().strip() or None
        return id_produit, quantite, motif

    def _entree(self):
        id_produit, quantite, motif = self._get_form_values()
        if id_produit is None: return

        if self.stock_service.entree(id_produit, quantite, motif or "Achat"):
            messagebox.showinfo("Succès", "Entrée enregistrée.")
            self.entry_quantite.delete(0, "end")
            self.entry_motif.delete(0, "end")
            self._load_data()
        else:
            messagebox.showerror("Erreur", "Échec de l'entrée.")

    def _sortie(self):
        id_produit, quantite, motif = self._get_form_values()
        if id_produit is None: return

        if self.stock_service.sortie(id_produit, quantite, motif or "Vente"):
            messagebox.showinfo("Succès", "Sortie enregistrée.")
            self.entry_quantite.delete(0, "end")
            self.entry_motif.delete(0, "end")
            self._load_data()
        else:
            messagebox.showerror("Erreur", "Stock insuffisant ou produit introuvable.")