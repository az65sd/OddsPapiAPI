import argparse
import json
from pathlib import Path

from oddspapi.core.client import OddsPapiClient


OUTPUT_DIR = Path(__file__).resolve().parent


def get_odds(fixture_id, bookmakers=None):
    """
    Retrieve odds for a given fixture ID from OddsPapi API.
    """

    params = {
        "fixtureId": fixture_id
    }

    if bookmakers:
        params["bookmakers"] = bookmakers

    with OddsPapiClient() as client:
        data = client.get("/odds", params=params)

    if data is None:
        raise RuntimeError("Failed to fetch odds from OddsPapi API.")

    return data


def save_odds(fixture_id, odds):
    """
    Save odds to a JSON file in the oddspapi directory.
    """

    output_file = OUTPUT_DIR / f"{fixture_id}.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(odds, file, indent=2, ensure_ascii=False)

    print(f"Odds saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Retrieve odds for a given fixture ID."
    )

    parser.add_argument(
        "--fixtureId",
        required=True,
        help="Fixture ID (e.g. id1000001761301153)."
    )

    parser.add_argument(
        "--bookmakers",
        required=False,
        help="Comma-separated bookmaker slugs (e.g. pinnacle,pin88)."
    )

    args = parser.parse_args()

    odds = get_odds(
        fixture_id=args.fixtureId,
        bookmakers=args.bookmakers
    )

    save_odds(
        fixture_id=args.fixtureId,
        odds=odds
    )


if __name__ == "__main__":
    main()
