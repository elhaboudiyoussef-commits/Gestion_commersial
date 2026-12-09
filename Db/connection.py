import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def Get_Connection():
    try:
        return mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "gestion_commerciale2"),
        )
    except Exception:
        return None