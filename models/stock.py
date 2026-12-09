from models.base import BaseModel


class Stock(BaseModel):

    def add_mouvement(self, id_produit, type_mvt, quantite, motif):
        sql = """
            INSERT INTO mouvement_stock (id_produit, type_mouvement, quantite, motif)
            VALUES (%s, %s, %s, %s)
        """
        return self._execute(sql, (id_produit, type_mvt, quantite, motif))

    def entree(self, id_produit, quantite, motif="Achat"):
        sql_update = "UPDATE produit SET quantite_stock = quantite_stock + %s WHERE id_produit = %s"
        success = self._execute(sql_update, (quantite, id_produit))
        if success is not None:
            self.add_mouvement(id_produit, "entree", quantite, motif)
            return True
        return False

    def sortie(self, id_produit, quantite, motif="Vente"):
        sql_check = "SELECT quantite_stock FROM produit WHERE id_produit = %s"
        produit = self._fetch(sql_check, (id_produit,), fetch=False)
        if not produit or produit["quantite_stock"] < quantite:
            return False
        sql_update = "UPDATE produit SET quantite_stock = quantite_stock - %s WHERE id_produit = %s"
        success = self._execute(sql_update, (quantite, id_produit))
        if success is not None:
            self.add_mouvement(id_produit, "sortie", quantite, motif)
            return True
        return False

    def get_mouvements(self, limite=100):
        sql = """
            SELECT m.id_mouvement, m.date_mouvement, m.type_mouvement,
                   m.quantite, m.motif, p.designation
            FROM mouvement_stock m
            JOIN produit p ON m.id_produit = p.id_produit
            ORDER BY m.date_mouvement DESC
            LIMIT %s
        """
        return self._fetch(sql, (limite,)) or []

    def get_alertes(self):
        sql = """
            SELECT id_produit, reference, designation,
                   quantite_stock, seuil_alerte
            FROM produit
            WHERE quantite_stock <= seuil_alerte
            ORDER BY quantite_stock ASC
        """
        return self._fetch(sql) or []