import datetime
from models.base import BaseModel


class Facture(BaseModel):

    def creer(self, id_commande, remise=0.0, mode_paiement="especes", statut_paiement="impaye"):
        sql_cmd = "SELECT total, statut FROM commande WHERE id_commande = %s"
        cmd = self._fetch(sql_cmd, (id_commande,), fetch=False)
        if not cmd or cmd["statut"] not in ("validee", "livree"):
            return False, "Commande introuvable ou non validée."

        if self._fetch("SELECT id_facture FROM facture WHERE id_commande = %s", (id_commande,), fetch=False):
            return False, "Facture existe déjà pour cette commande."

        total_cmd = float(cmd["total"])
        remise = float(remise)
        if remise < 0:
            return False, "La remise ne peut pas être négative."
        if remise > total_cmd:
            return False, "La remise dépasse le total de la commande."

        montant_total = total_cmd - remise
        numero = f"FAC-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"

        sql_insert = """
            INSERT INTO facture
            (numero_facture, id_commande, remise, montant_total, mode_paiement, statut_paiement)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        res = self._execute(
            sql_insert,
            (numero, id_commande, remise, montant_total, mode_paiement, statut_paiement),
        )
        if res:
            return True, numero
        return False, "Erreur lors de la création de la facture."

    def get_all(self):
        sql = """
            SELECT f.id_facture, f.numero_facture, f.date_facture, f.montant_total,
            f.statut_paiement, c.id_commande, cl.nom AS client
            FROM facture f
            JOIN commande c ON f.id_commande = c.id_commande
            JOIN client cl ON c.id_client = cl.id_client
            ORDER BY f.date_facture DESC
        """
        return self._fetch(sql) or []

    def get_by_commande(self, id_commande):
        sql = "SELECT * FROM facture WHERE id_commande = %s"
        return self._fetch(sql, (id_commande,), fetch=False)

    def update_statut_paiement(self, id_facture, statut):
        sql = "UPDATE facture SET statut_paiement = %s WHERE id_facture = %s"
        return self._execute(sql, (statut, id_facture))

    def generer_pdf(self, id_facture, chemin="/tmp/facture.pdf"):
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

        # 1. Get invoice data
        sql = """
            SELECT f.numero_facture, f.date_facture, f.remise, f.montant_total,
                   f.mode_paiement, f.statut_paiement, c.id_commande,
                   cl.nom, cl.telephone, cl.email, cl.adresse
            FROM facture f
            JOIN commande c ON f.id_commande = c.id_commande
            JOIN client cl ON c.id_client = cl.id_client
            WHERE f.id_facture = %s
        """
        facture = self._fetch(sql, (id_facture,), fetch=False)
        if not facture:
            return False, "Facture introuvable."

        # 2. Get lines
        sql_lignes = """
            SELECT p.designation, l.quantite, l.prix_unitaire,
                   (l.quantite * l.prix_unitaire) AS sous_total
            FROM ligne_commande l
            JOIN produit p ON l.id_produit = p.id_produit
            WHERE l.id_commande = %s
        """
        lignes = self._fetch(sql_lignes, (facture["id_commande"],)) or []

        # 3. Build PDF
        doc = SimpleDocTemplate(chemin, pagesize=A4,
                                leftMargin=2*cm, rightMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)
        story = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle("title", parent=styles["Heading1"],
                                     fontSize=22, textColor=colors.HexColor("#0d9488"),
                                     alignment=1, spaceAfter=10)

        # Header
        story.append(Paragraph("GESTION COMMERCIALE", title_style))
        story.append(Paragraph("Facture", styles["Heading2"]))
        story.append(Spacer(1, 0.5*cm))

        # Invoice info + Client info (2 columns)
        info_data = [
            ["N° Facture:", facture["numero_facture"],
             "Client:", facture["nom"]],
            ["Date:", str(facture["date_facture"])[:10],
             "Téléphone:", facture["telephone"] or "-"],
            ["Mode:", facture["mode_paiement"],
             "Email:", facture["email"] or "-"],
            ["Statut:", facture["statut_paiement"],
             "Adresse:", facture["adresse"] or "-"],
        ]
        info_table = Table(info_data, colWidths=[3*cm, 5*cm, 3*cm, 6*cm])
        info_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.8*cm))

        # Lines table
        data = [["Désignation", "Qté", "Prix Unitaire", "Sous-total"]]
        for l in lignes:
            data.append([
                l["designation"],
                str(l["quantite"]),
                f"{l['prix_unitaire']:.2f} DH",
                f"{l['sous_total']:.2f} DH",
            ])

        table = Table(data, colWidths=[8*cm, 2*cm, 3.5*cm, 3.5*cm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0d9488")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(table)
        story.append(Spacer(1, 0.8*cm))

        # Totals
        totals_data = [
            ["Remise:", f"{facture['remise']:.2f} DH"],
            ["TOTAL À PAYER:", f"{facture['montant_total']:.2f} DH"],
        ]
        totals_table = Table(totals_data, colWidths=[12*cm, 5*cm])
        totals_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 12),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("TEXTCOLOR", (0, 1), (-1, 1), colors.HexColor("#0d9488")),
            ("LINEABOVE", (0, 1), (-1, 1), 1.5, colors.HexColor("#0d9488")),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(totals_table)

        story.append(Spacer(1, 1.5*cm))
        story.append(Paragraph(
            "Merci de votre confiance !",
            ParagraphStyle("footer", parent=styles["Normal"],
                           fontSize=10, textColor=colors.grey, alignment=1)
        ))

        # 4. Build
        try:
            doc.build(story)
            return True, chemin
        except Exception as e:
            return False, f"Erreur PDF : {e}"