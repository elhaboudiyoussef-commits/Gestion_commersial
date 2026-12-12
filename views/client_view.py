import customtkinter as ctk
from tkinter import messagebox
from models.client import Client
from theme import COLORS


class ClientView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.client_service = Client()
        self.selected_id = None
        self._build_header()
        self._build_form()
        self._build_list()
        self._load_data()

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))
        ctk.CTkLabel(header, text="Clients", font=("Segoe UI", 26, "bold"),
                     text_color=COLORS["text_primary"]).pack(anchor="w")

    def _build_form(self):
        form = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=15)
        form.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(form, text="Nom:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=0, padx=10, pady=10, sticky="w")
        self.entry_nom = ctk.CTkEntry(form, width=200)
        self.entry_nom.grid(row=0, column=1, padx=5, pady=10)

        ctk.CTkLabel(form, text="Téléphone:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=2, padx=10, pady=10, sticky="w")
        self.entry_tel = ctk.CTkEntry(form, width=200)
        self.entry_tel.grid(row=0, column=3, padx=5, pady=10)

        ctk.CTkLabel(form, text="Email:",
                     text_color=COLORS["text_primary"]).grid(
            row=1, column=0, padx=10, pady=10, sticky="w")
        self.entry_email = ctk.CTkEntry(form, width=200)
        self.entry_email.grid(row=1, column=1, padx=5, pady=10)

        ctk.CTkLabel(form, text="Adresse:",
                     text_color=COLORS["text_primary"]).grid(
            row=1, column=2, padx=10, pady=10, sticky="w")
        self.entry_adresse = ctk.CTkEntry(form, width=200)
        self.entry_adresse.grid(row=1, column=3, padx=5, pady=10)

        self.btn_ajouter = ctk.CTkButton(
            form, text="Ajouter", width=100, command=self._add,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
        self.btn_ajouter.grid(row=2, column=0, padx=5, pady=10)

        self.btn_modifier = ctk.CTkButton(
            form, text="Modifier", width=100, command=self._update,
            state="disabled", fg_color=COLORS["warning"])
        self.btn_modifier.grid(row=2, column=1, padx=5, pady=10)

        self.btn_supprimer = ctk.CTkButton(
            form, text="Supprimer", width=100, command=self._delete,
            state="disabled", fg_color=COLORS["danger"])
        self.btn_supprimer.grid(row=2, column=2, padx=5, pady=10)

        ctk.CTkLabel(form, text="Recherche:",
                     text_color=COLORS["text_primary"]).grid(
            row=3, column=0, padx=10, pady=10, sticky="w")
        self.entry_search = ctk.CTkEntry(form, width=300,
                                          placeholder_text="Nom, Tél, Email...")
        self.entry_search.grid(row=3, column=1, columnspan=2, padx=5, pady=10,
                               sticky="w")

        self.btn_search = ctk.CTkButton(
            form, text="Chercher", width=100, command=self._search,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
        self.btn_search.grid(row=3, column=3, padx=5, pady=10)

    def _build_list(self):
        self.list_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg_card"])
        self.list_frame.pack(fill="both", expand=True, padx=30, pady=(10, 30))

    def _load_data(self, keyword=None):
        for w in self.list_frame.winfo_children():
            w.destroy()
        clients = (self.client_service.search(keyword) if keyword
                   else self.client_service.get_all())
        clients = clients or []

        if not clients:
            ctk.CTkLabel(self.list_frame, text="Aucun client",
                         text_color=COLORS["text_secondary"]).pack(pady=20)
            return

        for c in clients:
            row = ctk.CTkFrame(self.list_frame, fg_color=COLORS["bg_row"],
                               corner_radius=10)
            row.pack(fill="x", padx=10, pady=5)
            row.bind("<Button-1>",
                     lambda e, id_cli=c["id_client"]: self._on_select(id_cli))

            lbl_nom = ctk.CTkLabel(row, text=c["nom"], width=150, anchor="w",
                                   font=("Segoe UI", 12, "bold"),
                                   text_color=COLORS["text_primary"])
            lbl_nom.pack(side="left", padx=10, pady=8)
            lbl_nom.bind("<Button-1>",
                         lambda e, id_cli=c["id_client"]: self._on_select(id_cli))

            lbl_tel = ctk.CTkLabel(row, text=c["telephone"] or "", width=120,
                                   anchor="w", font=("Segoe UI", 12),
                                   text_color=COLORS["text_secondary"])
            lbl_tel.pack(side="left", padx=10, pady=8)
            lbl_tel.bind("<Button-1>",
                         lambda e, id_cli=c["id_client"]: self._on_select(id_cli))

            lbl_email = ctk.CTkLabel(row, text=c["email"] or "", width=200,
                                     anchor="w", font=("Segoe UI", 12),
                                     text_color=COLORS["text_secondary"])
            lbl_email.pack(side="left", padx=10, pady=8)
            lbl_email.bind("<Button-1>",
                           lambda e, id_cli=c["id_client"]: self._on_select(id_cli))

            lbl_adresse = ctk.CTkLabel(row, text=c["adresse"] or "", width=200,
                                       anchor="w", font=("Segoe UI", 12),
                                       text_color=COLORS["text_secondary"])
            lbl_adresse.pack(side="left", padx=10, pady=8)
            lbl_adresse.bind("<Button-1>",
                             lambda e, id_cli=c["id_client"]: self._on_select(id_cli))

    def _on_select(self, id_cli):
        data = self.client_service.get_by_id(id_cli)
        if data:
            self.entry_nom.delete(0, "end")
            self.entry_nom.insert(0, data["nom"])
            self.entry_tel.delete(0, "end")
            self.entry_tel.insert(0, data["telephone"] or "")
            self.entry_email.delete(0, "end")
            self.entry_email.insert(0, data["email"] or "")
            self.entry_adresse.delete(0, "end")
            self.entry_adresse.insert(0, data["adresse"] or "")
            self.selected_id = id_cli
            self.btn_modifier.configure(state="normal")
            self.btn_supprimer.configure(state="normal")

    def _add(self):
        nom = self.entry_nom.get().strip()
        if not nom:
            messagebox.showwarning("Attention", "Le nom est obligatoire.")
            return
        success = self.client_service.add(nom,
                                          self.entry_tel.get().strip(),
                                          self.entry_email.get().strip(),
                                          self.entry_adresse.get().strip())
        if success is not None and success > 0:
            self._clear_form()
            self._load_data()
        else:
            messagebox.showerror("Erreur", "Echec de l'ajout.")

    def _update(self):
        if self.selected_id is None:
            return
        if messagebox.askyesno("Confirmation", "Modifier ce client ?"):
            nom = self.entry_nom.get().strip()
            if not nom:
                messagebox.showwarning("Attention", "Le nom est obligatoire.")
                return
            # FIX: check update result (no false success message)
            if self.client_service.update(
                    self.selected_id, nom,
                    self.entry_tel.get().strip(),
                    self.entry_email.get().strip(),
                    self.entry_adresse.get().strip()) is None:
                messagebox.showerror("Erreur",
                                     "Échec de la modification.")
                return
            messagebox.showinfo("Succès", "Client modifié.")
            self._clear_form()
            self._load_data()

    def _delete(self):
        if self.selected_id is None:
            return
        if messagebox.askyesno("Confirmation", "Supprimer ce client ?"):
            # FIX #5: show an error when the DB refuses (FK constraint)
            if self.client_service.delete(self.selected_id) is None:
                messagebox.showerror(
                    "Erreur",
                    "Impossible de supprimer (client lié à des commandes).",
                )
                return
            self._clear_form()
            self._load_data()

    def _search(self):
        self._load_data(self.entry_search.get().strip())

    def _clear_form(self):
        self.entry_nom.delete(0, "end")
        self.entry_tel.delete(0, "end")
        self.entry_email.delete(0, "end")
        self.entry_adresse.delete(0, "end")
        self.selected_id = None
        self.btn_modifier.configure(state="disabled")
        self.btn_supprimer.configure(state="disabled")