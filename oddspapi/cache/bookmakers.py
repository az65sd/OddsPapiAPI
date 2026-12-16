
import json
from pathlib import Path

from oddspapi.core.client import OddsPapiClient


CACHE_FILE = Path(__file__).resolve().parents[2] / "data" / "cache" / "bookmakers.json"


def get_bookmakers():
    """
    Load bookmakers from local cache.
    If the cache does not exist, fetch data from OddsPapi API
    and save it locally.
    """

    # Load existing cache
    if CACHE_FILE.exists():
        with CACHE_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)

    # Fetch data from API
    with OddsPapiClient() as client:
        data = client.get("/bookmakers")

    if data is None:
        raise RuntimeError("Failed to fetch bookmakers from OddsPapi API.")

    # Create cache directory if necessary
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Save API response
    with CACHE_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    return data


if __name__ == "__main__":
    bookmakers = get_bookmakers()
    print(bookmakers)
