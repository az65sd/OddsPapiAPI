import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from oddspapi.core.client import OddsPapiClient


BASE_DIR = Path(__file__).resolve().parents[1]
SPORTS_FILE = BASE_DIR / "data" / "cache" / "sports.json"
PLANNING_DIR = BASE_DIR / "data" / "cache" / "planning"


def get_fixtures(sport, seconds):
    """
    Retrieve upcoming fixtures for a given sport over a defined period.

    Args:
        sport (str): Sport slug (e.g. soccer, basketball).
        seconds (int): Time window in seconds from now.

    Returns:
        tuple: Fixtures data and current UTC date.
    """

    if seconds <= 0:
        raise ValueError("Seconds must be greater than zero.")

    if not SPORTS_FILE.exists():
        raise FileNotFoundError(
            f"Sports cache not found: {SPORTS_FILE}. "
            "Run the sports cache first."
        )

    with SPORTS_FILE.open("r", encoding="utf-8") as file:
        sports = json.load(file)

    selected_sport = next(
        (item for item in sports if item.get("slug") == sport),
        None
    )

    if selected_sport is None:
        raise ValueError(f"Unknown sport slug: {sport}")

    sport_id = selected_sport["sportId"]

    # Calculate time window in UTC
    now = datetime.now(timezone.utc)
    end = now + timedelta(seconds=seconds)

    current_date = now.strftime("%Y-%m-%d")

    params = {
        "sportId": sport_id,
        "from": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "to": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "statusId": 0,
        "hasOdds": True
    }

    # Fetch fixtures from API
    with OddsPapiClient() as client:
        data = client.get("/fixtures", params=params)

    if data is None:
        raise RuntimeError("Failed to fetch fixtures from OddsPapi API.")

    return data, current_date


def save_fixtures(sport, current_date, fixtures):
    """
    Save fixtures to data/cache/planning/<date>_<sport>.json.
    """

    PLANNING_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{current_date}_{sport}.json"
    output_file = PLANNING_DIR / filename

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(fixtures, file, indent=2, ensure_ascii=False)

    print(f"Fixtures saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Retrieve upcoming fixtures for a given sport."
    )

    parser.add_argument(
        "--sport",
        required=True,
        help="Sport slug (e.g. soccer, basketball)."
    )

    parser.add_argument(
        "--seconds",
        required=True,
        type=int,
        help="Time window in seconds from now."
    )

    args = parser.parse_args()

    if args.seconds <= 0:
        parser.error("--seconds must be greater than zero.")

    # Generate current UTC date
    current_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # Check whether output file already exists
    output_file = PLANNING_DIR / f"{current_date}_{args.sport}.json"

    if output_file.exists():
        print(f"Planning file already exists: {output_file}")
        return

    fixtures, current_date = get_fixtures(
        sport=args.sport,
        seconds=args.seconds
    )

    save_fixtures(
        sport=args.sport,
        current_date=current_date,
        fixtures=fixtures
    )


if __name__ == "__main__":
    main()