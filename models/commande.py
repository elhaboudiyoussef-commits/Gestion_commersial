from models.base import BaseModel
from models.stock import Stock


class Commande(BaseModel):
    def __init__(self):
        super().__init__()
        self.stock_service = Stock()

    def creer(self, id_client):
        sql = "INSERT INTO commande (id_client, statut, total) VALUES (%s, 'en_attente', 0)"
        return self._execute(sql, (id_client,))

    def ajouter_ligne(self, id_commande, id_produit, quantite):
        sql_pro = "SELECT prix_vente FROM produit WHERE id_produit = %s"
        produit = self._fetch(sql_pro, (id_produit,), fetch=False)
        if not produit:
            return False, "Produit introuvable."

        cmd = self._fetch(
            "SELECT statut FROM commande WHERE id_commande = %s",
            (id_commande,), fetch=False,
        )
        if not cmd or cmd["statut"] != "en_attente":
            return False, "Commande non modifiable."

        prix_unitaire = produit["prix_vente"]
        sql_line = """
            INSERT INTO ligne_commande (id_commande, id_produit, quantite, prix_unitaire)
            VALUES (%s, %s, %s, %s)
        """
        res_line = self._execute(sql_line, (id_commande, id_produit, quantite, prix_unitaire))
        if not res_line:
            return False, "Erreur d'ajout de ligne."

        total_ligne = quantite * prix_unitaire
        self._execute(
            "UPDATE commande SET total = total + %s WHERE id_commande = %s",
            (total_ligne, id_commande),
        )
        return True, None

    def get_all(self):
        sql = """
            SELECT c.id_commande, c.date_commande, c.statut, c.total, cl.nom AS client
            FROM commande c
            JOIN client cl ON c.id_client = cl.id_client
            ORDER BY c.id_commande DESC
        """
        return self._fetch(sql) or []

    def get_lignes(self, id_commande):
        sql = """
            SELECT l.id_ligne, l.id_produit, p.designation, l.quantite,
                   l.prix_unitaire, (l.quantite * l.prix_unitaire) AS sous_total
            FROM ligne_commande l
            JOIN produit p ON l.id_produit = p.id_produit
            WHERE l.id_commande = %s
        """
        return self._fetch(sql, (id_commande,)) or []

    def supprimer_ligne(self, id_ligne):
        ligne = self._fetch(
            "SELECT id_commande, id_produit, quantite, prix_unitaire FROM ligne_commande WHERE id_ligne = %s",
            (id_ligne,), fetch=False,
        )
        if not ligne:
            return False, "Ligne introuvable."

        total_ligne = ligne["quantite"] * ligne["prix_unitaire"]
        if self._execute("DELETE FROM ligne_commande WHERE id_ligne = %s", (id_ligne,)) is None:
            return False, "Erreur suppression."

        self._execute(
            "UPDATE commande SET total = total - %s WHERE id_commande = %s",
            (total_ligne, ligne["id_commande"]),
        )
        return True, None

    def valider(self, id_commande):
        cmd = self._fetch(
            "SELECT statut FROM commande WHERE id_commande = %s",
            (id_commande,), fetch=False,
        )
        if not cmd or cmd["statut"] != "en_attente":
            return False, "Commande non validable."

        lignes = self.get_lignes(id_commande)
        if not lignes:
            return False, "Commande vide."

        for l in lignes:
            p = self._fetch(
                "SELECT quantite_stock FROM produit WHERE id_produit = %s",
                (l["id_produit"],), fetch=False,
            )
            if not p or p["quantite_stock"] < l["quantite"]:
                return False, f"Stock insuffisant pour {l['designation']}."

        for l in lignes:
            self.stock_service.sortie(l["id_produit"], l["quantite"], "Validation")

        self._execute(
            "UPDATE commande SET statut = 'validee' WHERE id_commande = %s",
            (id_commande,),
        )
        return True, None

    def livrer(self, id_commande):
        sql = "UPDATE commande SET statut = 'livree' WHERE id_commande = %s AND statut = 'validee'"
        return self._execute(sql, (id_commande,))

    def annuler(self, id_commande):
        cmd = self._fetch(
            "SELECT statut FROM commande WHERE id_commande = %s",
            (id_commande,), fetch=False,
        )
        if not cmd or cmd["statut"] not in ("en_attente", "validee"):
            return False, "Commande non annulable."

        if cmd["statut"] == "validee":
            lignes = self._fetch(
                "SELECT id_produit, quantite FROM ligne_commande WHERE id_commande = %s",
                (id_commande,),
            ) or []
            for l in lignes:
                self.stock_service.entree(l["id_produit"], l["quantite"], "Annulation commande")

        success = self._execute(
            "UPDATE commande SET statut = 'annulee' WHERE id_commande = %s",
            (id_commande,),
        )
        return (True, None) if success is not None else (False, "Erreur lors de l'annulation.")