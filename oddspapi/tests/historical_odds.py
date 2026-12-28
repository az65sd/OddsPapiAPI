import argparse
import json
from pathlib import Path

from oddspapi.core.client import OddsPapiClient


OUTPUT_DIR = Path(__file__).resolve().parent


def get_historical_odds(fixture_id, bookmakers):
    """
    Retrieve historical odds for a fixture from OddsPapi API.

    Args:
        fixture_id (str): Fixture ID.
        bookmakers (str): Comma-separated bookmaker slugs (max 3).
    """

    params = {
        "fixtureId": fixture_id,
        "bookmakers": bookmakers
    }

    with OddsPapiClient() as client:
        data = client.get(
            "/historical-odds",
            params=params
        )

    if data is None:
        raise RuntimeError(
            "Failed to fetch historical odds from OddsPapi API."
        )

    return data


def save_historical_odds(fixture_id, data):
    """
    Save historical odds API response to a JSON file.
    """

    output_file = OUTPUT_DIR / f"{fixture_id}.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    print(f"Historical odds saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Retrieve historical odds for a fixture."
    )

    parser.add_argument(
        "--fixtureId",
        required=True,
        help="Fixture ID."
    )

    parser.add_argument(
        "--bookmakers",
        required=True,
        help="Comma-separated bookmaker slugs (max 3)."
    )

    args = parser.parse_args()

    bookmakers = [
        bookmaker.strip()
        for bookmaker in args.bookmakers.split(",")
        if bookmaker.strip()
    ]

    if not bookmakers:
        parser.error("At least one bookmaker is required.")

    if len(bookmakers) > 3:
        parser.error("A maximum of 3 bookmakers is allowed.")

    bookmakers = ",".join(bookmakers)

    historical_odds = get_historical_odds(
        fixture_id=args.fixtureId,
        bookmakers=bookmakers
    )

    save_historical_odds(
        fixture_id=args.fixtureId,
        data=historical_odds
    )


if __name__ == "__main__":
    main()