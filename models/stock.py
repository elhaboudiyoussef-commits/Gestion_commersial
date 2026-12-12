from models.base import BaseModel


class Stock(BaseModel):

    def add_mouvement(self, id_produit, type_mvt, quantite, motif):
        # Insert a single stock movement (no transaction needed)
        sql = """
            INSERT INTO mouvement_stock (id_produit, type_mouvement, quantite, motif)
            VALUES (%s, %s, %s, %s)
        """
        return self._execute(sql, (id_produit, type_mvt, quantite, motif))

    def entree(self, id_produit, quantite, motif="Achat"):
        # Increase stock and record the movement in one transaction
        sql_update = (
            "UPDATE produit SET quantite_stock = quantite_stock + %s "
            "WHERE id_produit = %s"
        )
        sql_mvt = """
            INSERT INTO mouvement_stock (id_produit, type_mouvement, quantite, motif)
            VALUES (%s, 'entree', %s, %s)
        """
        return self._transaction([
            (sql_update, (quantite, id_produit), True),   # product must exist
            (sql_mvt, (id_produit, quantite, motif), False),
        ]) is not None

    def sortie(self, id_produit, quantite, motif="Vente"):
        # Decrease stock only if enough quantity, then log the movement
        sql_update = (
            "UPDATE produit SET quantite_stock = quantite_stock - %s "
            "WHERE id_produit = %s AND quantite_stock >= %s"
        )
        sql_mvt = """
            INSERT INTO mouvement_stock (id_produit, type_mouvement, quantite, motif)
            VALUES (%s, 'sortie', %s, %s)
        """
        return self._transaction([
            (sql_update, (quantite, id_produit, quantite), True),  # must affect 1 row
            (sql_mvt, (id_produit, quantite, motif), False),
        ]) is not None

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