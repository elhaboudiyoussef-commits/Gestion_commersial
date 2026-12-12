import customtkinter as ctk
from tkinter import messagebox
from models.categorie import Categorie
from theme import COLORS


class CategorieView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.service = Categorie()
        self.selected_id = None
        self._build_header()
        self._build_form()
        self._build_list()
        self._load_data()

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))
        ctk.CTkLabel(header, text="Catégories", font=("Segoe UI", 26, "bold"),
                     text_color=COLORS["text_primary"]).pack(anchor="w")

    def _build_form(self):
        form = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=15)
        form.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(form, text="Libelle:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=0, padx=15, pady=10, sticky="w")
        self.entry_libelle = ctk.CTkEntry(form, width=200)
        self.entry_libelle.grid(row=0, column=1, padx=5, pady=10)

        ctk.CTkLabel(form, text="Description:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=3, padx=15, pady=10, sticky="w")
        self.entry_description = ctk.CTkEntry(form, width=200)
        self.entry_description.grid(row=0, column=4, padx=5, pady=10)

        self.ajouter_btn = ctk.CTkButton(
            form, text="Ajouter", width=100, command=self._add,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
        self.ajouter_btn.grid(row=0, column=5, padx=15, pady=10, sticky="w")

        self.btn_supprimer = ctk.CTkButton(
            form, text="Supprimer", width=100, command=self._delete,
            fg_color=COLORS["danger"], hover_color="#b91c1c", state="disabled")
        self.btn_supprimer.grid(row=0, column=6, padx=15, pady=10, sticky="w")

        self.btn_modifier = ctk.CTkButton(
            form, text="Modifier", width=100, command=self._update,
            fg_color=COLORS["warning"],
            hover_color=COLORS.get("warning_hover", "#b45309"),
            state="disabled")
        self.btn_modifier.grid(row=0, column=7, padx=15, pady=10, sticky="w")

    def _build_list(self):
        self.list_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg_card"])
        self.list_frame.pack(fill="both", expand=True, padx=30, pady=(10, 30))

    def _load_data(self):
        for w in self.list_frame.winfo_children():
            w.destroy()

        categories = self.service.get_all() or []
        if not categories:
            ctk.CTkLabel(self.list_frame, text="Aucune catégorie",
                         text_color=COLORS["text_secondary"]).pack(pady=20)
            return

        for c in categories:
            row = ctk.CTkFrame(self.list_frame, fg_color=COLORS["bg_row"],
                               corner_radius=0)
            row.pack(fill="x", padx=10, pady=4)
            row.bind("<Button-1>",
                     lambda e, id_cat=c["id_categorie"]: self._on_select(id_cat))

            lbl_libelle = ctk.CTkLabel(row, text=c["libelle"], width=200,
                                       anchor="w",
                                       font=("Segoe UI", 15, "bold"),
                                       text_color=COLORS["text_primary"])
            lbl_libelle.pack(side="left", padx=10, pady=8)
            lbl_libelle.bind("<Button-1>",
                             lambda e, id_cat=c["id_categorie"]: self._on_select(id_cat))

            lbl_description = ctk.CTkLabel(row, text=c["description"] or "",
                                           width=200, anchor="w",
                                           font=("Segoe UI", 14, "bold"),
                                           text_color=COLORS["text_secondary"])
            lbl_description.pack(side="left", padx=10, pady=8)
            lbl_description.bind("<Button-1>",
                                 lambda e, id_cat=c["id_categorie"]: self._on_select(id_cat))

    def _on_select(self, id_cat):
        # Only select if the category was actually loaded
        data = self.service.get_by_id(id_cat)
        if not data:
            return

        self.entry_libelle.delete(0, "end")
        self.entry_libelle.insert(0, data["libelle"])
        self.entry_description.delete(0, "end")
        self.entry_description.insert(0, data["description"] or "")

        self.selected_id = id_cat
        self.btn_supprimer.configure(state="normal")
        self.btn_modifier.configure(state="normal")

    def _add(self):
        libelle = self.entry_libelle.get().strip()
        description = self.entry_description.get().strip()
        if not libelle:
            messagebox.showwarning("Attention", "Le libellé ne peut pas être vide.")
            return
        result = self.service.add(libelle, description)
        if result is None:
            # FIX #6: generic message (could be a connection error too)
            messagebox.showerror("Erreur",
                                 "Échec de l'ajout (libellé peut-être déjà utilisé).")
        else:
            self.entry_libelle.delete(0, "end")
            self.entry_description.delete(0, "end")
            self._load_data()

    def _update(self):
        if self.selected_id is None:
            return
        if not messagebox.askyesno("Confirmation", "Modifier cette catégorie ?"):
            return

        # FIX: check update result (no false success message)
        if self.service.update(self.selected_id,
                               self.entry_libelle.get(),
                               self.entry_description.get()) is None:
            messagebox.showerror(
                "Erreur",
                "Échec de la modification (libellé peut-être déjà utilisé).")
            return
        messagebox.showinfo("Succès", "Catégorie modifiée.")
        self._clear_form()

    def _delete(self):
        if self.selected_id is None:
            return
        if messagebox.askyesno("Confirmation", "Supprimer cette catégorie ?"):
            # FIX #5: show an error when the DB refuses (FK constraint)
            if self.service.delete(self.selected_id) is None:
                messagebox.showerror(
                    "Erreur",
                    "Impossible de supprimer (catégorie utilisée par des produits).",
                )
                return
            self._clear_form()

    def _clear_form(self):
        self.entry_libelle.delete(0, "end")
        self.entry_description.delete(0, "end")
        self.selected_id = None
        self.btn_supprimer.configure(state="disabled")
        self.btn_modifier.configure(state="disabled")
        self._load_data()