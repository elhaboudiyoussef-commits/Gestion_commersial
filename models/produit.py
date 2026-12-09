from models.base import BaseModel


class Produit(BaseModel):

    def add(self, reference, designation, prix_achat, prix_vente, seuil, id_categorie):
        sql = """
            INSERT INTO produit
            (reference, designation, prix_achat, prix_vente, quantite_stock, seuil_alerte, id_categorie)
            VALUES (%s, %s, %s, %s, 0, %s, %s)
        """
        return self._execute(
            sql,
            (reference, designation, prix_achat, prix_vente, seuil, id_categorie),
        )

    def get_all(self):
        sql = """
            SELECT p.id_produit, p.reference, p.designation, p.prix_achat,
            p.prix_vente, p.quantite_stock, p.seuil_alerte, c.libelle AS categorie
            FROM produit p
            JOIN categorie c ON p.id_categorie = c.id_categorie
            ORDER BY p.designation
        """
        return self._fetch(sql) or []

    def search(self, keyword):
        sql = """
            SELECT p.id_produit, p.reference, p.designation, p.prix_achat,
            p.prix_vente, p.quantite_stock, p.seuil_alerte, c.libelle AS categorie
            FROM produit p
            JOIN categorie c ON p.id_categorie = c.id_categorie
            WHERE p.reference LIKE %s OR p.designation LIKE %s
            ORDER BY p.designation
        """
        val = f"%{keyword}%"
        return self._fetch(sql, (val, val)) or []

    def get_by_id(self, id_produit):
        sql = """
            SELECT id_produit, reference, designation, prix_achat,
                prix_vente, quantite_stock, seuil_alerte, id_categorie
            FROM produit WHERE id_produit = %s
        """
        return self._fetch(sql, (id_produit,), fetch=False)

    def update(self, id_produit, reference, designation, prix_achat, prix_vente, seuil, id_categorie):
        sql = """
            UPDATE produit
            SET reference=%s, designation=%s, prix_achat=%s, prix_vente=%s,
                seuil_alerte=%s, id_categorie=%s
            WHERE id_produit=%s
        """
        return self._execute(
            sql,
            (reference, designation, prix_achat, prix_vente, seuil, id_categorie, id_produit),
        )

    def delete(self, id_produit):
        sql = "DELETE FROM produit WHERE id_produit=%s"
        return self._execute(sql, (id_produit,))