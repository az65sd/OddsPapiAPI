
import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from oddspapi.core.client import OddsPapiClient


BASE_DIR = Path(__file__).resolve().parents[1]
SPORTS_FILE = BASE_DIR / "data" / "cache" / "sports.json"
PLANNING_DIR = BASE_DIR / "data" / "planning"


def get_fixtures(sport, seconds):
    """
    Retrieve upcoming fixtures for a given sport over a defined period.

    Args:
        sport (str): Sport slug (e.g. soccer, basketball).
        seconds (int): Time window in seconds from now.

    Returns:
        tuple: Fixtures data, from_date and to_date.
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

    from_date = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    to_date = end.strftime("%Y-%m-%dT%H:%M:%SZ")

    params = {
        "sportId": sport_id,
        "from": from_date,
        "to": to_date,
        "statusId": 0,
        "hasOdds": True
    }

    # Fetch fixtures from API
    with OddsPapiClient() as client:
        data = client.get("/fixtures", params=params)

    if data is None:
        raise RuntimeError("Failed to fetch fixtures from OddsPapi API.")

    return data, from_date, to_date


def save_fixtures(sport, from_date, to_date, fixtures):
    """
    Save fixtures to data/planning/<sport>/<from_date>_<to_date>.json.
    """

    output_dir = PLANNING_DIR / sport
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{from_date}_{to_date}.json"
    output_file = output_dir / filename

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

    fixtures, from_date, to_date = get_fixtures(
        sport=args.sport,
        seconds=args.seconds
    )

    save_fixtures(
        sport=args.sport,
        from_date=from_date,
        to_date=to_date,
        fixtures=fixtures
    )


if __name__ == "__main__":
    main()
