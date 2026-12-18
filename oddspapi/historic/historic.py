import argparse
import json
import time
from datetime import datetime
from pathlib import Path

from oddspapi.core.client import OddsPapiClient


BASE_DIR = Path(__file__).resolve().parents[2]
SPORTS_FILE = BASE_DIR / "data" / "cache" / "sports.json"

BOOKMAKERS = [
    "pinnacle"
]

REQUEST_DELAY = 5


def get_sport_id(sport):
    """
    Retrieve sportId from the sports cache using the sport slug.
    """

    if not SPORTS_FILE.exists():
        raise FileNotFoundError(
            "data/cache/sports.json is not available. "
            "Run the following command from the repository root to create it: "
            "python -m oddspapi.cache.sports"
        )

    with SPORTS_FILE.open("r", encoding="utf-8") as file:
        sports = json.load(file)

    selected_sport = next(
        (item for item in sports if item.get("slug") == sport),
        None
    )

    if selected_sport is None:
        raise ValueError(f"Unknown sport slug: {sport}")

    return selected_sport["sportId"]


def get_tournament_id(sport, tournament):
    """
    Retrieve tournamentId from the tournament cache using tournamentSlug.
    """

    tournaments_file = (
        BASE_DIR / "data" / "cache" / "tournaments" / f"{sport}.json"
    )

    if not tournaments_file.exists():
        raise FileNotFoundError(
            f"data/cache/tournaments/{sport}.json is not available. "
            "Run the following command from the repository root to create it: "
            f"python -m oddspapi.cache.tournaments --sport {sport}"
        )

    with tournaments_file.open("r", encoding="utf-8") as file:
        tournaments = json.load(file)

    selected_tournament = next(
        (
            item for item in tournaments
            if item.get("tournamentSlug") == tournament
        ),
        None
    )

    if selected_tournament is None:
        raise ValueError(f"Unknown tournament slug: {tournament}")

    return selected_tournament["tournamentId"]


def get_fixtures(tournament_id, from_date):
    """
    Retrieve finished fixtures and their dates from OddsPapi.
    """

    params = {
        "tournamentId": tournament_id,
        "from": from_date,
        "statusId": 2
    }

    with OddsPapiClient() as client:
        data = client.get("/fixtures", params=params)

    if data is None:
        raise RuntimeError("Failed to fetch fixtures from OddsPapi API.")

    if not isinstance(data, list):
        raise ValueError("Unexpected API response: expected a JSON array.")

    fixtures = []

    for fixture in data:
        fixture_id = fixture.get("fixtureId")
        start_time = fixture.get("startTime")

        if not fixture_id or not start_time:
            continue

        try:
            fixture_date = datetime.fromisoformat(
                start_time.replace("Z", "+00:00")
            ).strftime("%Y-%m-%d")
        except (ValueError, AttributeError):
            raise ValueError(
                f"Invalid startTime for fixture {fixture_id}: {start_time}"
            )

        fixtures.append({
            "fixtureId": fixture_id,
            "date": fixture_date
        })

    return fixtures


def get_historical_odds(fixture_id, bookmaker):
    """
    Retrieve historical odds for a fixture and bookmaker from OddsPapi.
    """

    params = {
        "fixtureId": fixture_id,
        "bookmakers": bookmaker
    }

    with OddsPapiClient() as client:
        data = client.get("/historical-odds", params=params)

    if data is None:
        raise RuntimeError(
            f"Failed to fetch historical odds for fixture {fixture_id} "
            f"and bookmaker {bookmaker}."
        )

    if not isinstance(data, dict):
        raise ValueError(
            f"Unexpected API response for fixture {fixture_id} "
            f"and bookmaker {bookmaker}: expected a JSON object."
        )

    return data


def get_output_file(sport, category, tournament, date, fixture_id, bookmaker):
    """
    Build the output file path for a fixture and bookmaker.
    """

    return (
        BASE_DIR
        / "data"
        / "historic"
        / "raw"
        / sport
        / category
        / tournament
        / date
        / fixture_id
        / f"{bookmaker}.json"
    )


def save_historical_odds(data, output_file):
    """
    Save historical odds JSON for a fixture and bookmaker.
    """

    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    return output_file


def main():
    parser = argparse.ArgumentParser(
        description="Retrieve historical fixture IDs and odds from OddsPapi."
    )

    parser.add_argument(
        "--sport",
        required=True,
        help="Sport slug (e.g. soccer, basketball)."
    )

    parser.add_argument(
        "--category",
        required=True,
        help="Category slug."
    )

    parser.add_argument(
        "--tournament",
        required=True,
        help="Tournament slug."
    )

    parser.add_argument(
        "--from",
        dest="from_date",
        required=True,
        help="Start date (YYYY-MM-DD)."
    )

    args = parser.parse_args()

    try:
        # Validate date format
        datetime.strptime(args.from_date, "%Y-%m-%d")

        # Retrieve sportId
        sport_id = get_sport_id(args.sport)

        # Retrieve tournamentId
        tournament_id = get_tournament_id(
            args.sport,
            args.tournament
        )

        # Retrieve fixtures and their dates
        fixtures = get_fixtures(
            tournament_id,
            args.from_date
        )

        print(f"Found {len(fixtures)} finished fixtures.")
        print(f"Bookmakers to process: {', '.join(BOOKMAKERS)}")

        # Initialize counters
        saved_count = 0
        skipped_count = 0
        api_request_count = 0

        total_pairs = len(fixtures) * len(BOOKMAKERS)
        current_pair = 0

        # Process each fixture and bookmaker pair
        for fixture in fixtures:

            fixture_id = fixture["fixtureId"]
            fixture_date = fixture["date"]

            for bookmaker in BOOKMAKERS:

                current_pair += 1

                print(
                    f"\n[{current_pair}/{total_pairs}] "
                    f"Date: {fixture_date} | "
                    f"Fixture: {fixture_id} | "
                    f"Bookmaker: {bookmaker}"
                )

                # Build output file path
                output_file = get_output_file(
                    args.sport,
                    args.category,
                    args.tournament,
                    fixture_date,
                    fixture_id,
                    bookmaker
                )

                # Skip if this fixture/bookmaker pair already exists
                if output_file.exists():
                    print(
                        f"Historical odds for fixture {fixture_id} "
                        f"and bookmaker {bookmaker} already exist. "
                        "No need to pull again. Skipping."
                    )

                    skipped_count += 1
                    continue

                # Wait between actual API requests
                if api_request_count > 0:
                    time.sleep(REQUEST_DELAY)

                # Retrieve historical odds
                data = get_historical_odds(
                    fixture_id,
                    bookmaker
                )

                # Save historical odds
                save_historical_odds(data, output_file)

                saved_count += 1
                api_request_count += 1

                print(
                    f"Saved: {output_file.relative_to(BASE_DIR)}"
                )

        # Display execution summary
        result = {
            "sport": args.sport,
            "sportId": sport_id,
            "category": args.category,
            "tournament": args.tournament,
            "tournamentId": tournament_id,
            "from": args.from_date,
            "bookmakers": BOOKMAKERS,
            "fixtureCount": len(fixtures),
            "totalPairs": total_pairs,
            "savedCount": saved_count,
            "skippedCount": skipped_count,
            "apiRequestCount": api_request_count
        }

        print("\nProcessing completed.")
        print(json.dumps(result, indent=2, ensure_ascii=False))

    except (FileNotFoundError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()