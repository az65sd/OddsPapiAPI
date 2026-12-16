
import argparse
import json
from pathlib import Path

from oddspapi.core.client import OddsPapiClient


BASE_DIR = Path(__file__).resolve().parents[2]

SPORTS_FILE = BASE_DIR / "data" / "cache" / "sports.json"
CACHE_DIR = BASE_DIR / "data" / "cache" / "tournaments"


def get_tournaments(sport):
    """
    Load tournaments from local cache.
    If the cache does not exist, fetch data from OddsPapi API
    and save it locally.

    Args:
        sport (str): Sport slug (e.g. soccer, basketball).
    """

    # Check sports cache availability
    if not SPORTS_FILE.exists():
        raise FileNotFoundError(
            f"Sports cache not found: {SPORTS_FILE}. "
            "Run the sports cache first."
        )

    # Load sports cache
    with SPORTS_FILE.open("r", encoding="utf-8") as file:
        sports = json.load(file)

    # Find sport ID from slug
    selected_sport = next(
        (item for item in sports if item.get("slug") == sport),
        None
    )

    if selected_sport is None:
        raise ValueError(f"Unknown sport slug: {sport}")

    sport_id = selected_sport["sportId"]

    # Define cache file
    cache_file = CACHE_DIR / f"{sport}.json"

    # Load existing cache
    if cache_file.exists():
        with cache_file.open("r", encoding="utf-8") as file:
            return json.load(file)

    # Fetch data from API
    with OddsPapiClient() as client:
        data = client.get(
            "/tournaments",
            params={"sportId": sport_id}
        )

    if data is None:
        raise RuntimeError("Failed to fetch tournaments from OddsPapi API.")

    # Create cache directory if necessary
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    # Save API response
    with cache_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    return data


def main():
    parser = argparse.ArgumentParser(
        description="Retrieve and cache OddsPapi tournaments."
    )

    parser.add_argument(
        "--sport",
        required=True,
        help="Sport slug (e.g. soccer, basketball)."
    )

    args = parser.parse_args()

    tournaments = get_tournaments(sport=args.sport)

    print(tournaments)


if __name__ == "__main__":
    main()
