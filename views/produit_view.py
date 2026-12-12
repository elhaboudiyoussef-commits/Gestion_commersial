import customtkinter as ctk
from tkinter import messagebox
from models.produit import Produit
from models.categorie import Categorie
from models.stock import Stock
from theme import COLORS


class ProduitView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.pro_service = Produit()
        self.cat_service = Categorie()
        self.stock_service = Stock()
        self.selected_id = None

        self._build_header()
        self._build_form()
        self._build_list()
        self._load_data()
        self._load_categories()

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))
        ctk.CTkLabel(
            header, text="Produits", font=("Segoe UI", 26, "bold"),
            text_color=COLORS["text_primary"],
        ).pack(anchor="w")

    def _build_form(self):
        form = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=15)
        form.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(form, text="Réf:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=0, padx=10, pady=10, sticky="w")
        self.entry_ref = ctk.CTkEntry(form, width=120)
        self.entry_ref.grid(row=0, column=1, padx=5, pady=10)

        ctk.CTkLabel(form, text="Désignation:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=2, padx=10, pady=10, sticky="w")
        self.entry_designation = ctk.CTkEntry(form, width=180)
        self.entry_designation.grid(row=0, column=3, padx=5, pady=10)

        ctk.CTkLabel(form, text="Prix Achat:",
                     text_color=COLORS["text_primary"]).grid(
            row=1, column=0, padx=10, pady=10, sticky="w")
        self.entry_pa = ctk.CTkEntry(form, width=120)
        self.entry_pa.grid(row=1, column=1, padx=5, pady=10)

        ctk.CTkLabel(form, text="Prix Vente:",
                     text_color=COLORS["text_primary"]).grid(
            row=1, column=2, padx=10, pady=10, sticky="w")
        self.entry_pv = ctk.CTkEntry(form, width=180)
        self.entry_pv.grid(row=1, column=3, padx=5, pady=10)

        ctk.CTkLabel(form, text="Stock initial:",
                     text_color=COLORS["text_primary"]).grid(
            row=2, column=0, padx=10, pady=10, sticky="w")
        self.entry_stock = ctk.CTkEntry(form, width=120)
        self.entry_stock.grid(row=2, column=1, padx=5, pady=10)

        ctk.CTkLabel(form, text="Seuil Alerte:",
                     text_color=COLORS["text_primary"]).grid(
            row=2, column=2, padx=10, pady=10, sticky="w")
        self.entry_seuil = ctk.CTkEntry(form, width=180)
        self.entry_seuil.grid(row=2, column=3, padx=5, pady=10)

        ctk.CTkLabel(form, text="Catégorie:",
                     text_color=COLORS["text_primary"]).grid(
            row=3, column=0, padx=10, pady=10, sticky="w")
        self.combo_cat = ctk.CTkComboBox(form, width=180)
        self.combo_cat.grid(row=3, column=1, padx=5, pady=10)

        self.btn_ajouter = ctk.CTkButton(
            form, text="Ajouter", width=100, command=self._add,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
        self.btn_ajouter.grid(row=3, column=2, padx=5, pady=10)

        self.btn_modifier = ctk.CTkButton(
            form, text="Modifier", width=100, command=self._update,
            fg_color=COLORS["warning"],
            hover_color=COLORS["warning_hover"], state="disabled")
        self.btn_modifier.grid(row=3, column=3, padx=5, pady=10)

        self.btn_supprimer = ctk.CTkButton(
            form, text="Supprimer", width=100, command=self._delete,
            fg_color=COLORS["danger"], hover_color="#b91c1c", state="disabled")
        self.btn_supprimer.grid(row=3, column=4, padx=5, pady=10)

        ctk.CTkLabel(form, text="Recherche:",
                     text_color=COLORS["text_primary"]).grid(
            row=4, column=0, padx=10, pady=10, sticky="w")
        self.entry_search = ctk.CTkEntry(form, width=300,
                                          placeholder_text="Réf ou Désignation...")
        self.entry_search.grid(row=4, column=1, columnspan=2, padx=5, pady=10,
                               sticky="w")

        self.btn_search = ctk.CTkButton(
            form, text="Chercher", width=100, command=self._search,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
        self.btn_search.grid(row=4, column=3, padx=5, pady=10)

    def _build_list(self):
        self.list_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg_card"])
        self.list_frame.pack(fill="both", expand=True, padx=30, pady=(10, 30))

    def _load_categories(self):
        categories = self.cat_service.get_all() or []
        self.cat_map = {c["libelle"]: c["id_categorie"] for c in categories}
        cat_names = list(self.cat_map.keys())
        if cat_names:
            self.combo_cat.configure(values=cat_names)
            self.combo_cat.set(cat_names[0])
        else:
            self.combo_cat.configure(values=["Aucune catégorie"])
            self.combo_cat.set("Aucune catégorie")

    def _load_data(self, keyword=None):
        for w in self.list_frame.winfo_children():
            w.destroy()

        if keyword:
            produits = self.pro_service.search(keyword) or []
        else:
            produits = self.pro_service.get_all() or []

        if not produits:
            ctk.CTkLabel(self.list_frame, text="Aucun produit",
                         text_color=COLORS["text_secondary"]).pack(pady=20)
            return

        for p in produits:
            row = ctk.CTkFrame(self.list_frame, fg_color=COLORS["bg_row"],
                               corner_radius=10)
            row.pack(fill="x", padx=10, pady=5)
            row.bind("<Button-1>",
                     lambda e, id_p=p["id_produit"]: self._on_select(id_p))

            labels = [
                (p["reference"], 100, COLORS["text_primary"], "normal"),
                (p["designation"], 200, COLORS["text_primary"], "bold"),
                (f"{p['prix_achat']:.2f} DH", 100, COLORS["text_secondary"], "normal"),
                (f"{p['prix_vente']:.2f} DH", 100, COLORS["text_secondary"], "normal"),
                (f"Stock: {p['quantite_stock']}", 100,
                 COLORS["success"] if p["quantite_stock"] > p["seuil_alerte"]
                 else COLORS["danger"], "bold"),
                (f"Seuil: {p['seuil_alerte']}", 100, COLORS["text_secondary"], "normal"),
                (p["categorie"], 150, COLORS["text_secondary"], "normal"),
            ]

            for text, width, color, weight in labels:
                lbl = ctk.CTkLabel(row, text=text, width=width, anchor="w",
                                   font=("Segoe UI", 12, weight),
                                   text_color=color)
                lbl.pack(side="left", padx=10, pady=8)
                lbl.bind("<Button-1>",
                         lambda e, id_p=p["id_produit"]: self._on_select(id_p))

    def _on_select(self, id_produit):
        data = self.pro_service.get_by_id(id_produit)
        if data:
            self.entry_ref.delete(0, "end")
            self.entry_ref.insert(0, data["reference"])
            self.entry_designation.delete(0, "end")
            self.entry_designation.insert(0, data["designation"])
            self.entry_pa.delete(0, "end")
            self.entry_pa.insert(0, str(data["prix_achat"]))
            self.entry_pv.delete(0, "end")
            self.entry_pv.insert(0, str(data["prix_vente"]))
            self.entry_seuil.delete(0, "end")
            self.entry_seuil.insert(0, str(data["seuil_alerte"]))
            self.entry_stock.delete(0, "end")

            for libelle, id_cat in self.cat_map.items():
                if id_cat == data["id_categorie"]:
                    self.combo_cat.set(libelle)
                    break

        self.selected_id = id_produit
        self.btn_modifier.configure(state="normal")
        self.btn_supprimer.configure(state="normal")

    def _add(self):
        reference = self.entry_ref.get().strip()
        designation = self.entry_designation.get().strip()
        prix_achat = self.entry_pa.get().strip()
        prix_vente = self.entry_pv.get().strip()
        stock_init = self.entry_stock.get().strip()
        seuil = self.entry_seuil.get().strip()
        categorie_name = self.combo_cat.get()

        if not all([reference, designation, prix_achat, prix_vente,
                    stock_init, seuil, categorie_name]):
            messagebox.showerror("Erreur", "Tous les champs sont obligatoires.")
            return

        try:
            prix_achat = float(prix_achat)
            prix_vente = float(prix_vente)
            stock_init = int(stock_init)
            seuil = int(seuil)
        except ValueError:
            messagebox.showerror("Erreur",
                                 "Prix et stock doivent être des nombres valides.")
            return

        # FIX #7: reject negative values
        if prix_achat < 0 or prix_vente < 0 or seuil < 0 or stock_init < 0:
            messagebox.showerror("Erreur",
                                 "Les valeurs ne peuvent pas être négatives.")
            return

        id_categorie = self.cat_map.get(categorie_name)
        if id_categorie is None:
            messagebox.showerror("Erreur", "Catégorie invalide.")
            return

        new_id = self.pro_service.add(reference, designation, prix_achat,
                                      prix_vente, seuil, id_categorie)

        if new_id is not None and new_id > 0:
            if stock_init > 0:
                # FIX #3.3: check entree() result (was unchecked before)
                if not self.stock_service.entree(new_id, stock_init,
                                                 "Stock initial"):
                    messagebox.showwarning(
                        "Attention",
                        "Produit ajouté mais échec de l'enregistrement du stock initial.")
            messagebox.showinfo("Succès", "Produit ajouté avec succès.")
            self._clear_form()
            self._load_data()
        else:
            messagebox.showerror(
                "Erreur",
                "Échec de l'ajout (Référence peut-être déjà utilisée).")      
    def _update(self):
        if self.selected_id is None:
            return
        if not messagebox.askyesno("Confirmation", "Voulez-vous modifier ce produit ?"):
            return

        reference = self.entry_ref.get().strip()
        designation = self.entry_designation.get().strip()
        prix_achat = self.entry_pa.get().strip()
        prix_vente = self.entry_pv.get().strip()
        seuil = self.entry_seuil.get().strip()
        categorie_name = self.combo_cat.get()

        if not all([reference, designation, prix_achat, prix_vente,
                    seuil, categorie_name]):
            messagebox.showerror("Erreur", "Tous les champs sont obligatoires.")
            return

        try:
            prix_achat = float(prix_achat)
            prix_vente = float(prix_vente)
            seuil = int(seuil)
        except ValueError:
            messagebox.showerror("Erreur", "Valeurs numériques invalides.")
            return

        # FIX #7: reject negative values
        if prix_achat < 0 or prix_vente < 0 or seuil < 0:
            messagebox.showerror("Erreur",
                                 "Les valeurs ne peuvent pas être négatives.")
            return

        id_categorie = self.cat_map.get(categorie_name)
        if id_categorie is None:
            return

        # FIX: check update result (no false success message)
        if self.pro_service.update(self.selected_id, reference, designation,
                                   prix_achat, prix_vente, seuil,
                                   id_categorie) is None:
            messagebox.showerror(
                "Erreur",
                "Échec de la modification (référence peut-être déjà utilisée).")
            return
        messagebox.showinfo("Succès", "Produit modifié.")
        self._clear_form()
        self._load_data()

    def _delete(self):
        if self.selected_id is None:
            return
        if not messagebox.askyesno("Confirmation", "Voulez-vous supprimer ce produit ?"):
            return

        if self.pro_service.delete(self.selected_id) is not None:
            messagebox.showinfo("Succès", "Produit supprimé.")
            self._clear_form()
            self._load_data()
        else:
            messagebox.showerror(
                "Erreur",
                "Impossible de supprimer (le produit est utilisé dans des commandes).")

    def _search(self):
        keyword = self.entry_search.get().strip()
        self._load_data(keyword)

    def _clear_form(self):
        self.entry_ref.delete(0, "end")
        self.entry_designation.delete(0, "end")
        self.entry_pa.delete(0, "end")
        self.entry_pv.delete(0, "end")
        self.entry_stock.delete(0, "end")
        self.entry_seuil.delete(0, "end")
        self.selected_id = None
        self.btn_modifier.configure(state="disabled")
        self.btn_supprimer.configure(state="disabled")