import customtkinter as ctk
from tkinter import messagebox
from models.commande import Commande
from models.client import Client
from models.produit import Produit
from theme import COLORS


class CommandeView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.cmd_service = Commande()
        self.client_service = Client()
        self.pro_service = Produit()
        self.selected_id = None
        self.client_map = {}
        self.pro_map = {}

        self._build_header()
        self._build_create_form()
        self._build_list()
        self._build_details()
        self._load_data()

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))
        ctk.CTkLabel(header, text="Commandes", font=("Segoe UI", 26, "bold"),
                     text_color=COLORS["text_primary"]).pack(anchor="w")

    def _build_create_form(self):
        form = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=15)
        form.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(form, text="Client:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=0, padx=10, pady=10, sticky="w")
        self.combo_client = ctk.CTkComboBox(form, width=250)
        self.combo_client.grid(row=0, column=1, padx=5, pady=10)

        self.btn_creer = ctk.CTkButton(
            form, text="Créer Commande", width=150,
            command=self._creer_commande,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
        self.btn_creer.grid(row=0, column=2, padx=10, pady=10)

    def _build_list(self):
        ctk.CTkLabel(self, text="📋 Liste des commandes",
                     font=("Segoe UI", 16, "bold"),
                     text_color=COLORS["text_primary"]).pack(
            anchor="w", padx=30, pady=(15, 5))
        self.list_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg_card"],
                                                 height=180)
        self.list_frame.pack(fill="x", padx=30, pady=(0, 10))

    def _build_details(self):
        self.details_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.details_title = ctk.CTkLabel(self.details_frame, text="Détails",
                                          font=("Segoe UI", 16, "bold"),
                                          text_color=COLORS["text_primary"])
        self.details_title.pack(anchor="w", padx=10, pady=(5, 5))

        add_form = ctk.CTkFrame(self.details_frame, fg_color=COLORS["bg_card"],
                                corner_radius=10)
        add_form.pack(fill="x", pady=5)

        ctk.CTkLabel(add_form, text="Produit:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=0, padx=10, pady=8, sticky="w")
        self.combo_produit = ctk.CTkComboBox(add_form, width=250)
        self.combo_produit.grid(row=0, column=1, padx=5, pady=8)

        ctk.CTkLabel(add_form, text="Qté:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=2, padx=10, pady=8, sticky="w")
        self.entry_qte = ctk.CTkEntry(add_form, width=80)
        self.entry_qte.grid(row=0, column=3, padx=5, pady=8)

        self.btn_add_ligne = ctk.CTkButton(
            add_form, text="Ajouter Ligne", width=130,
            command=self._ajouter_ligne,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
        self.btn_add_ligne.grid(row=0, column=4, padx=10, pady=8)

        # Pack actions at the bottom first
        actions = ctk.CTkFrame(self.details_frame, fg_color="transparent")
        actions.pack(side="bottom", fill="x", pady=10)

        self.btn_valider = ctk.CTkButton(
            actions, text="Valider", width=110, command=self._valider,
            fg_color=COLORS["success"], hover_color="#15803d")
        self.btn_valider.pack(side="left", padx=5)
        self.btn_livrer = ctk.CTkButton(
            actions, text="Livrer", width=110, command=self._livrer,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
        self.btn_livrer.pack(side="left", padx=5)
        self.btn_annuler = ctk.CTkButton(
            actions, text="Annuler", width=110, command=self._annuler,
            fg_color=COLORS["danger"], hover_color="#b91c1c")
        self.btn_annuler.pack(side="left", padx=5)

        # Pack the lines frame to fill the remaining space
        self.lignes_frame = ctk.CTkScrollableFrame(self.details_frame,
                                                   fg_color=COLORS["bg_card"])
        self.lignes_frame.pack(fill="both", expand=True, pady=5)

    def _load_data(self):
        clients = self.client_service.get_all() or []
        self.client_map = {c["nom"]: c["id_client"] for c in clients}
        names = list(self.client_map.keys())
        if names:
            self.combo_client.configure(values=names)
            self.combo_client.set(names[0])

        produits = self.pro_service.get_all() or []
        self.pro_map = {f"{p['reference']} - {p['designation']}": p["id_produit"]
                        for p in produits}
        p_names = list(self.pro_map.keys())
        if p_names:
            self.combo_produit.configure(values=p_names)
            self.combo_produit.set(p_names[0])

        self._load_commandes()

    def _load_commandes(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        commandes = self.cmd_service.get_all() or []

        if not commandes:
            ctk.CTkLabel(self.list_frame, text="Aucune commande",
                         text_color=COLORS["text_secondary"]).pack(pady=20)
            return

        statut_colors = {
            "en_attente": COLORS.get("warning", "#d97706"),
            "validee": COLORS["success"],
            "livree": COLORS["accent"],
            "annulee": COLORS["danger"],
        }

        for c in commandes:
            row = ctk.CTkFrame(self.list_frame, fg_color=COLORS["bg_row"],
                               corner_radius=8)
            row.pack(fill="x", padx=5, pady=3)
            row.bind("<Button-1>",
                     lambda e, id_cmd=c["id_commande"]: self._on_select(id_cmd))

            labels = [
                (f"#{c['id_commande']}", 60, COLORS["text_secondary"], "normal"),
                (str(c["date_commande"]), 150, COLORS["text_secondary"], "normal"),
                (c["client"], 150, COLORS["text_primary"], "bold"),
                (c["statut"], 100,
                 statut_colors.get(c["statut"], COLORS["text_primary"]), "bold"),
                (f"{c['total']:.2f} DH", 100, COLORS["text_primary"], "bold"),
            ]

            for text, width, color, weight in labels:
                lbl = ctk.CTkLabel(row, text=text, width=width, anchor="w",
                                   font=("Segoe UI", 12, weight),
                                   text_color=color)
                lbl.pack(side="left", padx=8, pady=6)
                lbl.bind("<Button-1>",
                         lambda e, id_cmd=c["id_commande"]: self._on_select(id_cmd))

    def _on_select(self, id_commande):
        self.selected_id = id_commande
        if not self.details_frame.winfo_ismapped():
            self.details_frame.pack(fill="both", expand=True, padx=30,
                                    pady=(0, 30))
        self.details_title.configure(text=f"Détails — Commande #{id_commande}")
        self._load_lignes()

    def _load_lignes(self):
        for w in self.lignes_frame.winfo_children():
            w.destroy()
        if self.selected_id is None:
            return

        lignes = self.cmd_service.get_lignes(self.selected_id) or []
        if not lignes:
            ctk.CTkLabel(self.lignes_frame,
                         text="Aucune ligne (commande vide)",
                         text_color=COLORS["text_secondary"]).pack(pady=10)
            return

        for l in lignes:
            row = ctk.CTkFrame(self.lignes_frame, fg_color=COLORS["bg_row"],
                               corner_radius=8)
            row.pack(fill="x", padx=5, pady=3)

            ctk.CTkLabel(row, text=l["designation"], width=250, anchor="w",
                         font=("Segoe UI", 12, "bold"),
                         text_color=COLORS["text_primary"]).pack(
                side="left", padx=8, pady=6)
            ctk.CTkLabel(row, text=f"x{l['quantite']}", width=60, anchor="w",
                         font=("Segoe UI", 12),
                         text_color=COLORS["text_secondary"]).pack(
                side="left", padx=8, pady=6)
            ctk.CTkLabel(row, text=f"{l['prix_unitaire']:.2f} DH", width=100,
                         anchor="w", font=("Segoe UI", 12),
                         text_color=COLORS["text_secondary"]).pack(
                side="left", padx=8, pady=6)
            ctk.CTkLabel(row, text=f"{l['sous_total']:.2f} DH", width=120,
                         anchor="w", font=("Segoe UI", 12, "bold"),
                         text_color=COLORS["text_primary"]).pack(
                side="left", padx=8, pady=6)

            ctk.CTkButton(row, text="X", width=40,
                          command=lambda id_l=l["id_ligne"]: self._supprimer_ligne(id_l),
                          fg_color=COLORS["danger"],
                          hover_color="#b91c1c").pack(side="right", padx=8, pady=6)

    def _creer_commande(self):
        id_client = self.client_map.get(self.combo_client.get())
        if id_client is None:
            messagebox.showwarning("Attention", "Sélectionnez un client.")
            return

        new_id = self.cmd_service.creer(id_client)
        # FIX #3.2: show an error if creation failed (was silent)
        if new_id:
            messagebox.showinfo("Succès", f"Commande #{new_id} créée.")
            self._load_commandes()
            self._on_select(new_id)
        else:
            messagebox.showerror("Erreur", "Échec de la création de la commande.")

    def _ajouter_ligne(self):
        if self.selected_id is None:
            messagebox.showwarning("Attention", "Sélectionnez une commande.")
            return

        id_produit = self.pro_map.get(self.combo_produit.get())
        if id_produit is None:
            return

        qte_str = self.entry_qte.get().strip()
        if not qte_str.isdigit():
            messagebox.showwarning("Attention", "Quantité invalide.")
            return
        qte = int(qte_str)

        ok, msg = self.cmd_service.ajouter_ligne(self.selected_id, id_produit, qte)
        if ok:
            self.entry_qte.delete(0, "end")
            self._load_commandes()
            self._load_lignes()
        else:
            messagebox.showerror("Erreur", msg)

    def _supprimer_ligne(self, id_ligne):
        if messagebox.askyesno("Confirmation", "Supprimer cette ligne ?"):
            ok, msg = self.cmd_service.supprimer_ligne(id_ligne)
            if ok:
                self._load_commandes()
                self._load_lignes()
            else:
                messagebox.showerror("Erreur", msg)

    def _valider(self):
        if self.selected_id:
            ok, msg = self.cmd_service.valider(self.selected_id)
            if ok:
                messagebox.showinfo("Succès", "Commande validée.")
                self._load_commandes()
            else:
                messagebox.showerror("Erreur", msg)

    def _livrer(self):
        if self.selected_id and self.cmd_service.livrer(self.selected_id):
            messagebox.showinfo("Succès", "Commande livrée.")
            self._load_commandes()
        else:
            messagebox.showerror("Erreur", "Impossible de livrer.")

    def _annuler(self):
        if self.selected_id and messagebox.askyesno("Confirmation",
                                                    "Annuler cette commande ?"):
            ok, msg = self.cmd_service.annuler(self.selected_id)
            if ok:
                messagebox.showinfo("Succès", "Commande annulée.")
                self._load_commandes()
                self._load_lignes()
            else:
                messagebox.showerror("Erreur", msg)