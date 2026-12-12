import os
import mysql.connector
from dotenv import load_dotenv
from logger.logger import get_logger

load_dotenv()

log = get_logger(__name__)



def Get_Connection():
    try:
        return mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "gestion_commerciale"),
            auth_plugin='caching_sha2_password'#problem in autho when use pyinstaler
        )
    except mysql.connector.Error as e:
        log.error(
            "Connexion MySQL echouee | errno=%s | msg=%s",
            e.errno,
            e.msg,
        )
        return None