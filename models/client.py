from models.base import BaseModel


class Client(BaseModel):

    def add(self, nom, telephone="", email="", adresse=""):
        sql = """
            INSERT INTO client (nom, telephone, email, adresse)
            VALUES (%s, %s, %s, %s)
        """
        return self._execute(sql, (nom, telephone, email, adresse))

    def get_all(self):
        sql = "SELECT id_client, nom, telephone, email, adresse FROM client ORDER BY nom"
        return self._fetch(sql) or []

    def get_by_id(self, id_client):
        sql = "SELECT id_client, nom, telephone, email, adresse FROM client WHERE id_client = %s"
        return self._fetch(sql, (id_client,), fetch=False)

    def update(self, id_client, nom, telephone="", email="", adresse=""):
        sql = """
            UPDATE client
            SET nom = %s, telephone = %s, email = %s, adresse = %s
            WHERE id_client = %s
        """
        return self._execute(sql, (nom, telephone, email, adresse, id_client))

    def delete(self, id_client):
        sql = "DELETE FROM client WHERE id_client = %s"
        return self._execute(sql, (id_client,))

    def search(self, keyword):
        sql = """
            SELECT id_client, nom, telephone, email, adresse
            FROM client
            WHERE nom LIKE %s OR telephone LIKE %s OR email LIKE %s
            ORDER BY nom
        """
        val = f"%{keyword}%"
        return self._fetch(sql, (val, val, val)) or []