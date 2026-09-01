import json
import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


APP_NAME = os.getenv(
    "APP_NAME",
    "Nour Ops Assistant",
)

APP_VERSION = os.getenv(
    "APP_VERSION",
    "1.0.0",
)

DB_PATH = os.getenv(
    "DB_PATH",
    str(BASE_DIR / "store.db"),
)

AUDIT_LOG_PATH = os.getenv(
    "AUDIT_LOG_PATH",
    str(BASE_DIR / "logs" / "audit.log"),
)

GROQ_API_KEY = os.getenv(
    "GROQ_API_KEY",
)

GROQ_MODEL = os.getenv(
    # "GROQ_MODEL",
    # "llama-3.3-70b-versatile",
    "GROQ_MODEL", 
    "openai/gpt-oss-120b",
)

MCP_SERVER_PATH = os.getenv(
    "MCP_SERVER_PATH",
    str(BASE_DIR / "mcp_server.py"),
)

MAX_SQL_ROWS = int(
    os.getenv(
        "MAX_SQL_ROWS",
        "100",
    )
)

ADMIN_API_KEY = os.getenv(
    "ADMIN_API_KEY",
)

READONLY_API_KEY = os.getenv(
    "READONLY_API_KEY",
)


def get_role_from_api_key(api_key: str | None) -> str | None:
    if not api_key:
        return None

    if ADMIN_API_KEY and api_key == ADMIN_API_KEY:
        return "admin"

    if READONLY_API_KEY and api_key == READONLY_API_KEY:
        return "readonly"

    return None


def validate_configuration():
    missing = []

    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")

    if not ADMIN_API_KEY:
        missing.append("ADMIN_API_KEY")

    if not READONLY_API_KEY:
        missing.append("READONLY_API_KEY")

    if missing:
        raise RuntimeError(
            "Missing environment variables: "
            + ", ".join(missing)
        )