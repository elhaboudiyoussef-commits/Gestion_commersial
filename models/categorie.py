from models.base import BaseModel


class Categorie(BaseModel):

    def add(self, libelle, description=""):
        sql = "INSERT INTO categorie (libelle, description) VALUES (%s, %s)"
        return self._execute(sql, (libelle, description))

    def get_all(self):
        sql = "SELECT id_categorie, libelle, description FROM categorie ORDER BY libelle"
        return self._fetch(sql)

    def get_by_id(self, id_categorie):
        sql = "SELECT id_categorie, libelle, description FROM categorie WHERE id_categorie = %s"
        return self._fetch(sql, (id_categorie,), fetch=False)

    def update(self, id_categorie, libelle, description=""):
        sql = "UPDATE categorie SET libelle=%s, description=%s WHERE id_categorie=%s"
        return self._execute(sql, (libelle, description, id_categorie))

    def delete(self, id_categorie):
        sql = "DELETE FROM categorie WHERE id_categorie=%s"
        return self._execute(sql, (id_categorie,))