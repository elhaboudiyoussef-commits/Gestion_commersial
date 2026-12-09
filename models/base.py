from Db.connection import Get_Connection
from logger.logger import get_logger

log = get_logger(__name__)


class BaseModel:

    def _execute(self, sql, params=()):
        conn = Get_Connection()
        if conn is None:
            return None
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params)
            conn.commit()
            if cursor.lastrowid:
                return cursor.lastrowid
            return cursor.rowcount
        except Exception:
            conn.rollback()
            log.exception("Erreur sql: %s", sql)
            return None
        finally:
            cursor.close()
            conn.close()

    def _fetch(self, sql, params=(), fetch=True):
        cursor = None
        conn = Get_Connection()
        if conn is None:
            log.error("Connexion impossible pour : %s", sql)
            return [] if fetch else None
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(sql, params)
            if fetch:
                return cursor.fetchall()
            return cursor.fetchone()
        except Exception:
            log.exception("Erreur sql: %s", sql)
            return [] if fetch else None
        finally:
            if cursor is not None:
                cursor.close()
            conn.close()