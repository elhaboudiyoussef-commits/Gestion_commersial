import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

print("=== Configuration lue depuis .env ===")
print("HOST     :", os.getenv("DB_HOST"))
print("USER     :", os.getenv("DB_USER"))
print("PASSWORD :", "***" if os.getenv("DB_PASSWORD") else "(vide)")
print("NAME     :", os.getenv("DB_NAME"))
print("=" * 40)

try:
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "gestion_commerciale"),
    )
    print("✅ CONNEXION RÉUSSIE !")
    print("Database :", conn.database)
    conn.close()

except mysql.connector.Error as e:
    print("❌ ERREUR MySQL :")
    print("   Code    :", e.errno)
    print("   Message :", e.msg)
    print("   SQLSTATE:", e.sqlstate)

except Exception as e:
    print("❌ ERREUR GÉNÉRALE :")
    print("   Type    :", type(e).__name__)
    print("   Message :", e)