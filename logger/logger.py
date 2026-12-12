import logging
import os

# FIX: absolute path so logs/ is always inside the project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    filename=os.path.join(LOG_DIR, "app.log"),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

# FIX #8: silence mysql.connector INFO spam (auth plugin messages)
logging.getLogger("mysql.connector").setLevel(logging.WARNING)


def get_logger(name):
    return logging.getLogger(name)