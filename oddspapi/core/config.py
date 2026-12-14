import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]

load_dotenv(ROOT_DIR / ".env")

ODDSPAPI_API_KEY = os.getenv("ODDSPAPI_API_KEY")
ODDSPAPI_BASE_URL = os.getenv("ODDSPAPI_BASE_URL")

if not ODDSPAPI_API_KEY:
    raise ValueError("Missing ODDSPAPI_API_KEY in .env")

if not ODDSPAPI_BASE_URL:
    raise ValueError("Missing ODDSPAPI_BASE_URL in .env")