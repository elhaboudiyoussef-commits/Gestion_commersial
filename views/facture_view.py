import customtkinter as ctk
from tkinter import messagebox, filedialog
from models.facture import Facture
from models.commande import Commande
from theme import COLORS


class FactureView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.facture_service = Facture()
        self.cmd_service = Commande()
        self.cmd_map = {}

        self._build_header()
        self._build_form()
        self._build_list()
        self._load_data()

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(25, 15))
        ctk.CTkLabel(header, text="Factures", font=("Segoe UI", 26, "bold"),
                     text_color=COLORS["text_primary"]).pack(anchor="w")

    def _build_form(self):
        form = ctk.CTkFrame(self, fg_color=COLORS["bg_card"], corner_radius=15)
        form.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(form, text="Commande validée:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=0, padx=10, pady=10, sticky="w")
        self.combo_cmd = ctk.CTkComboBox(form, width=250)
        self.combo_cmd.grid(row=0, column=1, padx=5, pady=10)

        ctk.CTkLabel(form, text="Remise (DH):",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=2, padx=10, pady=10, sticky="w")
        self.entry_remise = ctk.CTkEntry(form, width=100)
        self.entry_remise.insert(0, "0")
        self.entry_remise.grid(row=0, column=3, padx=5, pady=10)

        ctk.CTkLabel(form, text="Paiement:",
                     text_color=COLORS["text_primary"]).grid(
            row=0, column=4, padx=10, pady=10, sticky="w")
        self.combo_paiement = ctk.CTkComboBox(
            form, values=["especes", "carte", "virement", "cheque"], width=120)
        self.combo_paiement.grid(row=0, column=5, padx=5, pady=10)

        self.btn_creer = ctk.CTkButton(
            form, text="Générer Facture", width=140, command=self._creer_facture,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
        self.btn_creer.grid(row=0, column=6, padx=15, pady=10)

    def _build_list(self):
        self.list_frame = ctk.CTkScrollableFrame(self, fg_color=COLORS["bg_card"])
        self.list_frame.pack(fill="both", expand=True, padx=30, pady=(10, 30))

    def _load_data(self):
        all_cmds = self.cmd_service.get_all() or []
        factures = self.facture_service.get_all() or []

        # FIX #3.1: exclude orders that already have an invoice
        deja_facturees = {f["id_commande"] for f in factures}
        valid_cmds = [
            c for c in all_cmds
            if c["statut"] in ("validee", "livree")
            and c["id_commande"] not in deja_facturees
        ]

        self.cmd_map = {
            f"CMD #{c['id_commande']} - {c['client']} ({c['total']:.2f} DH)": c["id_commande"]
            for c in valid_cmds
        }
        names = list(self.cmd_map.keys())

        if names:
            self.combo_cmd.configure(values=names)
            self.combo_cmd.set(names[0])
        else:
            self.combo_cmd.configure(values=["Aucune commande disponible"])
            self.combo_cmd.set("Aucune commande disponible")

        self._load_factures()

    def _format_date(self, date_value):
        # Show date in a readable form (dd/mm/YYYY HH:MM)
        try:
            return date_value.strftime("%d/%m/%Y %H:%M")
        except AttributeError:
            return str(date_value)[:16]

    def _load_factures(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        factures = self.facture_service.get_all() or []

        if not factures:
            ctk.CTkLabel(self.list_frame, text="Aucune facture",
                         text_color=COLORS["text_secondary"]).pack(pady=20)
            return

        for f in factures:
            row = ctk.CTkFrame(self.list_frame, fg_color=COLORS["bg_row"],
                               corner_radius=8)
            row.pack(fill="x", padx=5, pady=3)

            statut_color = (COLORS["success"] if f["statut_paiement"] == "paye"
                            else COLORS["danger"])

            ctk.CTkLabel(row, text=f["numero_facture"], width=150, anchor="w",
                         font=("Segoe UI", 12, "bold"),
                         text_color=COLORS["text_primary"]).pack(
                side="left", padx=8, pady=6)
            ctk.CTkLabel(row, text=self._format_date(f["date_facture"]),
                         width=150, anchor="w",
                         font=("Segoe UI", 11),
                         text_color=COLORS["text_secondary"]).pack(
                side="left", padx=8, pady=6)
            ctk.CTkLabel(row, text=f["client"], width=150, anchor="w",
                         font=("Segoe UI", 12),
                         text_color=COLORS["text_primary"]).pack(
                side="left", padx=8, pady=6)
            ctk.CTkLabel(row, text=f"{f['montant_total']:.2f} DH",
                         width=100, anchor="w",
                         font=("Segoe UI", 12, "bold"),
                         text_color=COLORS["text_primary"]).pack(
                side="left", padx=8, pady=6)
            ctk.CTkLabel(row, text=f["statut_paiement"], width=100, anchor="w",
                         font=("Segoe UI", 12, "bold"),
                         text_color=statut_color).pack(
                side="left", padx=8, pady=6)

            ctk.CTkButton(
                row, text="📄 PDF", width=80,
                command=lambda id_f=f["id_facture"]: self._telecharger_pdf(id_f),
                fg_color=COLORS["accent"],
                hover_color=COLORS["accent_hover"]).pack(
                side="right", padx=8, pady=6)

            if f["statut_paiement"] != "paye":
                ctk.CTkButton(
                    row, text="Marquer Payé", width=100,
                    command=lambda id_f=f["id_facture"]: self._marquer_paye(id_f),
                    fg_color=COLORS["success"]).pack(
                    side="right", padx=8, pady=6)

    def _creer_facture(self):
        cmd_str = self.combo_cmd.get()
        id_cmd = self.cmd_map.get(cmd_str)

        if id_cmd is None:
            messagebox.showwarning("Attention",
                                   "Sélectionnez une commande valide.")
            return

        try:
            remise = float(self.entry_remise.get().strip())
        except ValueError:
            messagebox.showwarning("Attention", "Remise invalide.")
            return

        mode = self.combo_paiement.get()
        ok, result = self.facture_service.creer(id_cmd, remise, mode, "impaye")

        if ok:
            messagebox.showinfo("Succès", f"Facture {result} générée.")
            self._load_data()
        else:
            messagebox.showerror("Erreur", result)

    def _marquer_paye(self, id_facture):
        if messagebox.askyesno("Confirmation",
                               "Marquer cette facture comme payée ?"):
            if self.facture_service.update_statut_paiement(id_facture, "paye"):
                self._load_data()
            else:
                messagebox.showerror("Erreur", "Échec de la mise à jour.")

    def _telecharger_pdf(self, id_facture):
        chemin = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Fichiers PDF", "*.pdf")],
            title="Enregistrer la facture en PDF",
            initialfile=f"facture_{id_facture}.pdf",
        )
        if not chemin:
            return

        ok, result = self.facture_service.generer_pdf(id_facture, chemin)
        if ok:
            messagebox.showinfo("Succès", f"PDF généré avec succès :\n{result}")
        else:
            messagebox.showerror("Erreur", result)