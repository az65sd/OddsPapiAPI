import argparse
import csv
import httpx
import json
import math
import shutil
import time
import yaml

from datetime import datetime, timedelta, timezone
from pathlib import Path

from oddspapi.core.client import OddsPapiClient


BASE_DIR = Path(__file__).resolve().parents[2]

SPORTS_FILE = BASE_DIR / "data" / "cache" / "sports.json"
BOOKMAKERS_CONFIG_FILE = BASE_DIR / "config" / "bookmakers.yaml"
MARKETS_FILE = BASE_DIR / "data" / "cache" / "markets.json"

REQUEST_DELAY = 3.5

SINGLE_OUTCOME_BOOKMAKERS = {
    "betfair-ex",
    "polymarket",
}

# Map CSV score columns to periods returned by the scores endpoint.
# Add new sports here when their score periods are known.
SCORE_PERIODS_BY_SPORT = {
    "soccer": {
        "fulltime": "fulltime",
        "p1": "p1",
        "p2": "p2",
    },
    # Add new sport periods here
}

BASE_CSV_COLUMNS = [
    "fixtureId",
    "bookmakers",
    "status",
    "startTime",
    "participant1Name",
    "participant2Name",
]


def parse_arguments():
    parser = argparse.ArgumentParser()

    parser.add_argument("--sport", required=True)
    parser.add_argument("--category", required=True)
    parser.add_argument("--tournament", required=True)
    parser.add_argument("--from", dest="from_date", required=True)
    parser.add_argument("--period", required=True)
    parser.add_argument("--marketType", required=True)
    parser.add_argument("--handicap", type=float, required=True)

    return parser.parse_args()


def validate_date(date_string):
    try:
        datetime.strptime(date_string, "%Y-%m-%d")
    except ValueError:
        raise ValueError(
            "Invalid date format. Expected format: YYYY-MM-DD."
        )


def load_json_file(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"{file_path} is not available.")

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_sport_id(sport):
    data = load_json_file(SPORTS_FILE)

    for item in data:
        if item.get("slug") == sport:
            return item["sportId"]

    raise ValueError(f"Sport '{sport}' was not found in sports.json.")


def get_tournament_id(sport, tournament):
    tournament_file = (
        BASE_DIR
        / "data"
        / "cache"
        / "tournaments"
        / f"{sport}.json"
    )

    if not tournament_file.exists():
        raise FileNotFoundError(
            f"{tournament_file} is not available. "
            "Run the following command from the repository root to create it: "
            f"python -m oddspapi.cache.tournaments --sport {sport}"
        )

    data = load_json_file(tournament_file)

    for item in data:
        if item.get("tournamentSlug") == tournament:
            return item["tournamentId"]

    raise ValueError(
        f"Tournament '{tournament}' was not found in {tournament_file}."
    )


def get_bookmakers():
    if not BOOKMAKERS_CONFIG_FILE.exists():
        raise FileNotFoundError(
            f"{BOOKMAKERS_CONFIG_FILE} is not available."
        )

    with BOOKMAKERS_CONFIG_FILE.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError(
            "Invalid bookmakers.yaml structure."
        )

    bookmakers = data.get("bookmakers")

    if not isinstance(bookmakers, dict) or not bookmakers:
        raise ValueError(
            "No bookmakers found in the bookmakers.yaml configuration."
        )

    return list(bookmakers.keys())


def get_market(sport_id, period, market_type, handicap):
    data = load_json_file(MARKETS_FILE)

    matches = [
        market
        for market in data
        if market.get("sportId") == sport_id
        and market.get("period") == period
        and market.get("marketType") == market_type
        and math.isclose(
            float(market.get("handicap", 0)),
            handicap,
            rel_tol=0,
            abs_tol=1e-9,
        )
    ]

    if not matches:
        raise ValueError(
            "No matching market found for "
            f"sportId={sport_id}, period={period}, "
            f"marketType={market_type}, handicap={handicap}."
        )

    if len(matches) > 1:
        raise ValueError(
            "Multiple matching markets found. "
            "Please check the markets cache."
        )

    return matches[0]


def get_score_periods(sport):
    if sport not in SCORE_PERIODS_BY_SPORT:
        raise ValueError(
            f"Score periods are not configured for sport '{sport}'. "
            "Add this sport to SCORE_PERIODS_BY_SPORT."
        )

    return SCORE_PERIODS_BY_SPORT[sport]


def get_fixtures(client, tournament_id, from_date):
    params = {
        "tournamentId": tournament_id,
        "from": from_date,
        "statusId": 2,
    }

    response = client.get("/fixtures", params=params)

    if not isinstance(response, list):
        raise ValueError("Unexpected response from fixtures endpoint.")

    fixtures = []

    for item in response:
        fixtures.append({
            "fixtureId": item["fixtureId"],
            "startTime": item["startTime"],
            "participant1Name": item["participant1Name"],
            "participant2Name": item["participant2Name"],
        })

    return fixtures


def get_scores(client, fixture_id):
    response = client.get(
        "/scores",
        params={"fixtureId": fixture_id},
    )

    if not isinstance(response, dict):
        raise ValueError("Unexpected response from scores endpoint.")

    return response


def extract_scores(response, score_periods):
    scores = {
        column: None
        for column in score_periods
    }

    periods = (
        response.get("scores", {})
        .get("periods", {})
    )

    for column, period_name in score_periods.items():
        period_data = periods.get(period_name)

        if not period_data:
            continue

        participant1_score = period_data.get("participant1Score")
        participant2_score = period_data.get("participant2Score")

        if participant1_score is None or participant2_score is None:
            continue

        scores[column] = (
            f"{participant1_score}-{participant2_score}"
        )

    return scores


def get_output_file(sport, category, tournament, market_type, period, handicap):
    handicap_slug = str(handicap)

    output_dir = (
        BASE_DIR
        / "data"
        / "historic"
        / "raw"
        / sport
        / category
        / tournament
        / market_type
        / period
        / handicap_slug
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    return output_dir / "data.csv"


def get_raw_output_file(
    sport,
    category,
    tournament,
    market_type,
    period,
    handicap,
    fixture_id,
    bookmaker,
):
    handicap_slug = str(handicap)

    output_dir = (
        BASE_DIR
        / "data"
        / "historic"
        / "raw"
        / sport
        / category
        / tournament
        / market_type
        / period
        / handicap_slug
        / fixture_id
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    return output_dir / f"{bookmaker}.json"


def save_historical_odds(
    response,
    sport,
    category,
    tournament,
    market_type,
    period,
    handicap,
    fixture_id,
    bookmaker,
):
    output_file = get_raw_output_file(
        sport,
        category,
        tournament,
        market_type,
        period,
        handicap,
        fixture_id,
        bookmaker,
    )

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(response, file, ensure_ascii=False, indent=2)


def get_csv_columns(market, score_periods):
    columns = BASE_CSV_COLUMNS.copy()

    for outcome in market["outcomes"]:
        outcome_id = outcome["outcomeId"]

        for quote_type in (
            "openingOddPrice",
            "openingOddLimit",
            "t-15mOddPrice",
            "t-15mOddLimit",
            "closingOddPrice",
            "closingOddLimit",
        ):
            columns.append(f"{quote_type}{outcome_id}")

    columns.extend(score_periods.keys())

    return columns


def get_existing_fixture_bookmakers(output_file):
    existing = set()

    if not output_file.exists() or output_file.stat().st_size == 0:
        return existing

    with output_file.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            fixture_id = row.get("fixtureId")
            bookmaker = row.get("bookmakers")

            if fixture_id and bookmaker:
                existing.add((fixture_id, bookmaker))

    return existing


def filter_new_fixture_bookmakers(
    fixtures,
    bookmakers,
    existing_combinations,
):
    new_combinations = []

    for fixture in fixtures:
        for bookmaker in bookmakers:
            combination = (fixture["fixtureId"], bookmaker)

            if combination not in existing_combinations:
                new_combinations.append((fixture, bookmaker))

    return new_combinations


def request_historical_odds(client, fixture_id, bookmaker, outcome_ids):
    params = {
        "fixtureId": fixture_id,
        "bookmakers": bookmaker,
        "outcomeId": ",".join(map(str, outcome_ids)),
    }

    try:
        return client.get("/historical-odds", params=params)

    finally:
        time.sleep(REQUEST_DELAY)


def merge_historical_odds_responses(
    base_response,
    new_response,
    bookmaker,
    market_id,
):
    market_key = str(market_id)

    base_outcomes = (
        base_response["bookmakers"][bookmaker]
        ["markets"][market_key]["outcomes"]
    )

    new_outcomes = (
        new_response["bookmakers"][bookmaker]
        ["markets"][market_key]["outcomes"]
    )

    base_outcomes.update(new_outcomes)

    return base_response


def download_historical_odds(
    client,
    fixture_id,
    bookmaker,
    outcome_ids,
    market_id,
):
    if bookmaker not in SINGLE_OUTCOME_BOOKMAKERS:
        return request_historical_odds(
            client,
            fixture_id,
            bookmaker,
            outcome_ids,
        )

    combined_response = None

    for outcome_id in outcome_ids:
        response = request_historical_odds(
            client,
            fixture_id,
            bookmaker,
            [outcome_id],
        )

        if combined_response is None:
            combined_response = response
        else:
            combined_response = merge_historical_odds_responses(
                combined_response,
                response,
                bookmaker,
                market_id,
            )

    return combined_response


def parse_timestamp(timestamp):
    if isinstance(timestamp, (int, float)):
        return datetime.fromtimestamp(timestamp, tz=timezone.utc)

    parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed.astimezone(timezone.utc)


def extract_odds(response, bookmaker, market, start_time):
    bookmaker_data = response["bookmakers"][bookmaker]

    market_data = bookmaker_data["markets"][str(market["marketId"])]

    if bookmaker_data.get("exchangeMeta") is not None:
        raise ValueError(
            f"Bookmaker '{bookmaker}' has a non-null exchangeMeta. "
            "This bookmaker requires separate extraction handling."
        )

    kickoff = parse_timestamp(start_time)

    t_minus_15 = kickoff - timedelta(minutes=15)

    odds = {}

    for outcome in market["outcomes"]:
        outcome_id = outcome["outcomeId"]
        outcome_key = str(outcome_id)

        odds[f"openingOddPrice{outcome_id}"] = None
        odds[f"openingOddLimit{outcome_id}"] = None

        odds[f"t-15mOddPrice{outcome_id}"] = None
        odds[f"t-15mOddLimit{outcome_id}"] = None

        odds[f"closingOddPrice{outcome_id}"] = None
        odds[f"closingOddLimit{outcome_id}"] = None

        outcome_data = market_data["outcomes"].get(outcome_key)

        if not outcome_data:
            continue

        players = outcome_data.get("players", {})
        player_data = players.get("0", [])

        if not player_data:
            continue

        price_history = player_data

        opening_quote = price_history[0]

        odds[f"openingOddPrice{outcome_id}"] = opening_quote.get("price")
        odds[f"openingOddLimit{outcome_id}"] = opening_quote.get("limit")

        t15_quotes = [
            quote
            for quote in price_history
            if parse_timestamp(quote["createdAt"]) <= t_minus_15
        ]

        if t15_quotes:
            t15_quote = max(
                t15_quotes,
                key=lambda quote: parse_timestamp(quote["createdAt"]),
            )

            odds[f"t-15mOddPrice{outcome_id}"] = t15_quote.get("price")
            odds[f"t-15mOddLimit{outcome_id}"] = t15_quote.get("limit")

        closing_quotes = [
            quote
            for quote in price_history
            if parse_timestamp(quote["createdAt"]) <= kickoff
        ]

        if closing_quotes:
            closing_quote = max(
                closing_quotes,
                key=lambda quote: parse_timestamp(quote["createdAt"]),
            )

            odds[f"closingOddPrice{outcome_id}"] = closing_quote.get("price")
            odds[f"closingOddLimit{outcome_id}"] = closing_quote.get("limit")

    return odds


def build_csv_row(fixture, bookmaker, odds, status):
    row = {
        "fixtureId": fixture["fixtureId"],
        "bookmakers": bookmaker,
        "status": status,
        "startTime": fixture["startTime"],
        "participant1Name": fixture["participant1Name"],
        "participant2Name": fixture["participant2Name"],
    }

    if odds is not None:
        row.update(odds)

    return row


def write_fixture_rows(output_file, rows, csv_columns):
    if not rows:
        return

    file_exists = output_file.exists() and output_file.stat().st_size > 0

    with output_file.open("a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=csv_columns,
            extrasaction="ignore",
        )

        if not file_exists:
            writer.writeheader()

        writer.writerows(rows)


def main():
    args = parse_arguments()

    validate_date(args.from_date)

    sport_id = get_sport_id(args.sport)

    tournament_id = get_tournament_id(
        args.sport,
        args.tournament,
    )

    bookmakers = get_bookmakers()

    market = get_market(
        sport_id,
        args.period,
        args.marketType,
        args.handicap,
    )

    score_periods = get_score_periods(args.sport)

    outcome_ids = [
        outcome["outcomeId"]
        for outcome in market["outcomes"]
    ]

    output_file = get_output_file(
        args.sport,
        args.category,
        args.tournament,
        args.marketType,
        args.period,
        args.handicap,
    )

    csv_columns = get_csv_columns(market, score_periods)

    with OddsPapiClient() as client:
        fixtures = get_fixtures(
            client,
            tournament_id,
            args.from_date,
        )

        existing_combinations = get_existing_fixture_bookmakers(
            output_file
        )

        new_combinations = filter_new_fixture_bookmakers(
            fixtures,
            bookmakers,
            existing_combinations,
        )

        print(f"Bookmakers selected: {len(bookmakers)}")
        print(f"Fixtures retrieved: {len(fixtures)}")
        print(
            "New fixture/bookmaker combinations: "
            f"{len(new_combinations)}"
        )

        success_count = 0
        error_count = 0
        score_error_count = 0

        # Group new bookmaker combinations by fixture.
        new_bookmakers_by_fixture = {}

        for fixture, bookmaker in new_combinations:
            fixture_id = fixture["fixtureId"]

            if fixture_id not in new_bookmakers_by_fixture:
                new_bookmakers_by_fixture[fixture_id] = []

            new_bookmakers_by_fixture[fixture_id].append(bookmaker)

        for fixture in fixtures:
            fixture_id = fixture["fixtureId"]

            fixture_bookmakers = new_bookmakers_by_fixture.get(
                fixture_id,
                [],
            )

            if not fixture_bookmakers:
                continue

            print(f"\n[FIXTURE] {fixture_id}")

            fixture_rows = []

            # Process every bookmaker before requesting the fixture scores.
            for bookmaker in fixture_bookmakers:
                try:
                    response = download_historical_odds(
                        client,
                        fixture_id,
                        bookmaker,
                        outcome_ids,
                        market["marketId"],
                    )

                    save_historical_odds(
                        response,
                        args.sport,
                        args.category,
                        args.tournament,
                        args.marketType,
                        args.period,
                        args.handicap,
                        fixture_id,
                        bookmaker,
                    )

                    odds = extract_odds(
                        response,
                        bookmaker,
                        market,
                        fixture["startTime"],
                    )

                    fixture_rows.append(
                        build_csv_row(
                            fixture,
                            bookmaker,
                            odds,
                            status="SUCCESS",
                        )
                    )

                    success_count += 1

                    print(
                        f"[SUCCESS] {fixture_id} | {bookmaker}"
                    )

                except httpx.HTTPStatusError as error:
                    error_count += 1

                    status_code = error.response.status_code

                    print(
                        f"[HTTP ERROR {status_code}] "
                        f"{fixture_id} | {bookmaker}"
                    )

                    print(f"Response: {error.response.text}")

                    fixture_rows.append(
                        build_csv_row(
                            fixture,
                            bookmaker,
                            None,
                            status="HTTP ERROR",
                        )
                    )

                except httpx.RequestError as error:
                    error_count += 1

                    print(
                        f"[REQUEST ERROR] "
                        f"{fixture_id} | {bookmaker} | {error}"
                    )

                except Exception as error:
                    error_count += 1

                    print(
                        f"[ERROR] "
                        f"{fixture_id} | {bookmaker} | "
                        f"{type(error).__name__}: {error}"
                    )

            # One scores request per fixture, after all bookmakers.
            fixture_scores = {
                column: None
                for column in score_periods
            }

            try:
                scores_response = get_scores(client, fixture_id)

                fixture_scores = extract_scores(
                    scores_response,
                    score_periods,
                )

                print(
                    f"[SCORES] {fixture_id} | "
                    f"{fixture_scores}"
                )

            except Exception as error:
                score_error_count += 1

                print(
                    f"[SCORES ERROR] {fixture_id} | "
                    f"{type(error).__name__}: {error}"
                )

            # Apply the same fixture scores to every bookmaker row.
            for row in fixture_rows:
                row.update(fixture_scores)

            # Write all rows for this fixture together.
            write_fixture_rows(
                output_file,
                fixture_rows,
                csv_columns,
            )

            # Delete the fixture directory after its CSV rows are written.
            if fixture_rows:
                raw_fixture_dir = (
                    BASE_DIR
                    / "data"
                    / "historic"
                    / "raw"
                    / args.sport
                    / args.category
                    / args.tournament
                    / args.marketType
                    / args.period
                    / str(args.handicap)
                    / fixture_id
                )

                if raw_fixture_dir.exists():
                    shutil.rmtree(raw_fixture_dir)

                    print(
                        f"[DELETED] Raw files for fixture {fixture_id}"
                    )

        print("\nExtraction completed.")
        print(f"Successful: {success_count}")
        print(f"Errors: {error_count}")
        print(f"Scores errors: {score_error_count}")
        print(f"CSV file: {output_file}")


if __name__ == "__main__":
    main()