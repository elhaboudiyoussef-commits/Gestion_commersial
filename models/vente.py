from models.base import BaseModel


class Vente(BaseModel):

    def get_chiffre_affaires(self):
        # Total paid revenue (after discount)
        sql = "SELECT SUM(montant_total) AS total FROM facture WHERE statut_paiement = 'paye'"
        result = self._fetch(sql, fetch=False)
        return float(result["total"]) if result and result["total"] else 0.0

    def top_produits(self, limite=5):
        # Top N best-selling products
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
        # Real margin after discount = paid revenue - purchase cost
        sql = """
            SELECT
                (SELECT COALESCE(SUM(f.montant_total), 0)
                 FROM facture f
                 WHERE f.statut_paiement = 'paye')
                -
                (SELECT COALESCE(SUM(l.quantite * p.prix_achat), 0)
                 FROM ligne_commande l
                 JOIN commande c ON l.id_commande = c.id_commande
                 JOIN facture f ON f.id_commande = c.id_commande
                 JOIN produit p ON l.id_produit = p.id_produit
                 WHERE f.statut_paiement = 'paye')
                AS marge
        """
        result = self._fetch(sql, fetch=False)
        return float(result["marge"]) if result and result["marge"] else 0.0