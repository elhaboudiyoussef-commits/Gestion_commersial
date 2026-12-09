from models.base import BaseModel


class Vente(BaseModel):

    def get_chiffre_affaires(self):
        sql = "SELECT SUM(montant_total) AS total FROM facture WHERE statut_paiement = 'paye'"
        result = self._fetch(sql, fetch=False)
        return float(result["total"]) if result and result["total"] else 0.0

    def top_produits(self, limite=5):
        sql = """
            SELECT p.designation, SUM(l.quantite) AS total_vendus
            FROM ligne_commande l
            JOIN commande c ON l.id_commande = c.id_commande
            JOIN produit p ON l.id_produit = p.id_produit
            WHERE c.statut IN ('validee', 'livree')
            GROUP BY p.id_produit, p.designation
            ORDER BY total_vendus DESC
            LIMIT %s
        """
        return self._fetch(sql, (limite,)) or []

    def marge_totale(self):
        sql = """
            SELECT SUM(l.quantite * (l.prix_unitaire - p.prix_achat)) AS marge
            FROM ligne_commande l
            JOIN commande c ON l.id_commande = c.id_commande
            JOIN produit p ON l.id_produit = p.id_produit
            WHERE c.statut IN ('validee', 'livree')
        """
        result = self._fetch(sql, fetch=False)
        return float(result["marge"]) if result and result["marge"] else 0.0