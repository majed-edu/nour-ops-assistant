import os
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()


BASE_DIR = Path(__file__).resolve().parent

DB_PATH = os.getenv(
    "DB_PATH",
    str(BASE_DIR / "store.db")
)

AUDIT_LOG = os.getenv(
    "AUDIT_LOG",
    str(BASE_DIR / "logs" / "audit.log")
)

MODEL = os.getenv(
    "MODEL",
    "openai/gpt-oss-20b"
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

API_HOST = os.getenv(
    "API_HOST",
    "127.0.0.1"
)

API_PORT = int(
    os.getenv("API_PORT", "8000")
)

API_KEY_READONLY = os.getenv(
    "API_KEY_READONLY",
    "change-me-readonly"
)

API_KEY_ADMIN = os.getenv(
    "API_KEY_ADMIN",
    "change-me-admin"
)

LOW_STOCK_THRESHOLD = int(
    os.getenv(
        "LOW_STOCK_THRESHOLD",
        "10"
    )
)

MAX_SQL_ROWS = int(
    os.getenv(
        "MAX_SQL_ROWS",
        "100"
    )
)


def get_role_from_api_key(api_key: str):

    if api_key == API_KEY_ADMIN:
        return "admin"

    if api_key == API_KEY_READONLY:
        return "readonly"

    return None