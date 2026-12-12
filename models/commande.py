from models.base import BaseModel
from models.stock import Stock


class Commande(BaseModel):
    def __init__(self):
        super().__init__()
        self.stock_service = Stock()

    def creer(self, id_client):
        # Create a new empty order in "en_attente" status
        sql = "INSERT INTO commande (id_client, statut, total) VALUES (%s, 'en_attente', 0)"
        return self._execute(sql, (id_client,))

    def ajouter_ligne(self, id_commande, id_produit, quantite):
        # Add a product line to an "en_attente" order (atomic, validated)
        def work(cursor):
            cursor.execute(
                "SELECT statut FROM commande WHERE id_commande = %s FOR UPDATE",
                (id_commande,),
            )
            cmd = cursor.fetchone()
            if not cmd:
                return (False, "Commande introuvable.")
            if cmd["statut"] != "en_attente":
                return (False, "Commande non modifiable.")

            try:
                q = int(quantite)
            except (TypeError, ValueError):
                return (False, "Quantité invalide.")
            if q <= 0:
                return (False, "La quantité doit être positive.")

            cursor.execute(
                "SELECT prix_vente FROM produit WHERE id_produit = %s",
                (id_produit,),
            )
            produit = cursor.fetchone()
            if not produit:
                return (False, "Produit introuvable.")
            prix_unitaire = produit["prix_vente"]

            cursor.execute(
                "SELECT id_ligne FROM ligne_commande "
                "WHERE id_commande = %s AND id_produit = %s",
                (id_commande, id_produit),
            )
            if cursor.fetchone():
                return (False, "Ce produit est déjà dans la commande.")

            cursor.execute(
                "INSERT INTO ligne_commande "
                "(id_commande, id_produit, quantite, prix_unitaire) "
                "VALUES (%s, %s, %s, %s)",
                (id_commande, id_produit, q, prix_unitaire),
            )
            cursor.execute(
                "UPDATE commande SET total = total + %s WHERE id_commande = %s",
                (q * prix_unitaire, id_commande),
            )
            return (True, None)

        return self._locked_transaction(work)

    def get_all(self):
        # Return all orders with client name
        sql = """
            SELECT c.id_commande, c.date_commande, c.statut, c.total, cl.nom AS client
            FROM commande c
            JOIN client cl ON c.id_client = cl.id_client
            ORDER BY c.id_commande DESC
        """
        return self._fetch(sql) or []

    def get_lignes(self, id_commande):
        # Return all lines of an order
        sql = """
            SELECT l.id_ligne, l.id_produit, p.designation, l.quantite,
                   l.prix_unitaire, (l.quantite * l.prix_unitaire) AS sous_total
            FROM ligne_commande l
            JOIN produit p ON l.id_produit = p.id_produit
            WHERE l.id_commande = %s
        """
        return self._fetch(sql, (id_commande,)) or []

    def supprimer_ligne(self, id_ligne):
        # Delete a line and update the order total (atomic)
        def work(cursor):
            cursor.execute(
                "SELECT id_commande, quantite, prix_unitaire "
                "FROM ligne_commande WHERE id_ligne = %s FOR UPDATE",
                (id_ligne,),
            )
            ligne = cursor.fetchone()
            if not ligne:
                return (False, "Ligne introuvable.")

            total_ligne = ligne["quantite"] * ligne["prix_unitaire"]
            cursor.execute(
                "DELETE FROM ligne_commande WHERE id_ligne = %s",
                (id_ligne,),
            )
            cursor.execute(
                "UPDATE commande SET total = total - %s WHERE id_commande = %s",
                (total_ligne, ligne["id_commande"]),
            )
            return (True, None)

        return self._locked_transaction(work)

    def valider(self, id_commande):
        # Validate an order: lock rows, check stock, deduct stock, log movements.
        def work(cursor):
            cursor.execute(
                "SELECT statut FROM commande WHERE id_commande = %s FOR UPDATE",
                (id_commande,),
            )
            cmd = cursor.fetchone()
            if not cmd:
                return (False, "Commande introuvable.")
            if cmd["statut"] != "en_attente":
                return (False, "Commande non validable.")

            # FIX #4: ORDER BY prevents deadlocks between concurrent orders
            cursor.execute(
                """
                SELECT p.id_produit, p.designation, p.quantite_stock,
                       l.quantite AS qte_cmd
                FROM ligne_commande l
                JOIN produit p ON p.id_produit = l.id_produit
                WHERE l.id_commande = %s
                ORDER BY p.id_produit
                FOR UPDATE
                """,
                (id_commande,),
            )
            lignes = cursor.fetchall()
            if not lignes:
                return (False, "Commande vide.")

            for l in lignes:
                if l["quantite_stock"] < l["qte_cmd"]:
                    return (False, f"Stock insuffisant pour {l['designation']}.")

            for l in lignes:
                cursor.execute(
                    "UPDATE produit SET quantite_stock = quantite_stock - %s "
                    "WHERE id_produit = %s",
                    (l["qte_cmd"], l["id_produit"]),
                )
                cursor.execute(
                    "INSERT INTO mouvement_stock "
                    "(id_produit, type_mouvement, quantite, motif) "
                    "VALUES (%s, 'sortie', %s, 'Validation')",
                    (l["id_produit"], l["qte_cmd"]),
                )

            cursor.execute(
                "UPDATE commande SET statut = 'validee' WHERE id_commande = %s",
                (id_commande,),
            )
            return (True, None)

        return self._locked_transaction(work)

    def livrer(self, id_commande):
        # FIX #1: use _transaction with check_affected so 0 rows = failure
        sql = "UPDATE commande SET statut = 'livree' WHERE id_commande = %s AND statut = 'validee'"
        return self._transaction([(sql, (id_commande,), True)])

    def annuler(self, id_commande):
        # Cancel an order; restore stock if it was already validated (atomic)
        def work(cursor):
            cursor.execute(
                "SELECT statut FROM commande WHERE id_commande = %s FOR UPDATE",
                (id_commande,),
            )
            cmd = cursor.fetchone()
            if not cmd or cmd["statut"] not in ("en_attente", "validee"):
                return (False, "Commande non annulable.")

            # FIX #3: refuse to cancel if an invoice already exists
            cursor.execute(
                "SELECT id_facture FROM facture WHERE id_commande = %s",
                (id_commande,),
            )
            if cursor.fetchone():
                return (False, "Impossible: une facture existe pour cette commande.")

            if cmd["statut"] == "validee":
                cursor.execute(
                    "SELECT id_produit, quantite FROM ligne_commande "
                    "WHERE id_commande = %s",
                    (id_commande,),
                )
                lignes = cursor.fetchall()
                for l in lignes:
                    cursor.execute(
                        "UPDATE produit SET quantite_stock = quantite_stock + %s "
                        "WHERE id_produit = %s",
                        (l["quantite"], l["id_produit"]),
                    )
                    cursor.execute(
                        "INSERT INTO mouvement_stock "
                        "(id_produit, type_mouvement, quantite, motif) "
                        "VALUES (%s, 'entree', %s, 'Annulation commande')",
                        (l["id_produit"], l["quantite"]),
                    )

            cursor.execute(
                "UPDATE commande SET statut = 'annulee' WHERE id_commande = %s",
                (id_commande,),
            )
            return (True, None)

        return self._locked_transaction(work)