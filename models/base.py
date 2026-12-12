from Db.connection import Get_Connection
from logger.logger import get_logger

log = get_logger(__name__)


class BaseModel:

    def _execute(self, sql, params=()):
        # Insert / Update / Delete helper
        conn = Get_Connection()
        if conn is None:
            return None
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params)
            conn.commit()
            if cursor.lastrowid:
                return cursor.lastrowid
            return True
        except Exception:
            conn.rollback()
            log.exception("Erreur sql: %s", sql)
            return None
        finally:
            cursor.close()
            conn.close()

    def _fetch(self, sql, params=(), fetch=True):
        # Select helper (returns list or single row)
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

    def _transaction(self, statements):
        # Each statement is: (sql, params, check_affected)
        conn = Get_Connection()
        if conn is None:
            return None
        cursor = conn.cursor()
        try:
            for sql, params, check_affected in statements:
                cursor.execute(sql, params)
                if check_affected and cursor.rowcount == 0:
                    conn.rollback()
                    return None
            conn.commit()
            return True
        except Exception:
            conn.rollback()
            log.exception("Transaction echouee")
            return None
        finally:
            cursor.close()
            conn.close()

    def _locked_transaction(self, work):
        # Run work(cursor) inside a transaction with row locks.
        # work(cursor) must return (True, payload) to commit or (False, msg) to rollback.
        conn = Get_Connection()
        if conn is None:
            return (False, "Connexion impossible.")
        cursor = conn.cursor(dictionary=True)
        try:
            conn.start_transaction()
            ok, payload = work(cursor)
            if ok:
                conn.commit()
            else:
                conn.rollback()
            return (ok, payload)
        except Exception:
            conn.rollback()
            log.exception("Locked transaction echouee")
            return (False, "Erreur interne.")
        finally:
            cursor.close()
            conn.close()