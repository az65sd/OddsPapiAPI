import argparse
import json
from pathlib import Path

from ..core.client import OddsPapiClient


OUTPUT_DIR = Path(__file__).parent


def get_scores(fixture_id):
    """
    Retrieve scores for a fixture from OddsPapi API.

    Args:
        fixture_id (str): Fixture ID.
    """

    with OddsPapiClient() as client:
        data = client.get(
            "/scores",
            params={"fixtureId": fixture_id}
        )

    if data is None:
        raise RuntimeError(
            "Failed to fetch scores from OddsPapi API."
        )

    return data


def save_scores(fixture_id, data):
    """
    Save scores API response to a JSON file.
    """

    output_file = OUTPUT_DIR / f"{fixture_id}.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    return output_file


def main():
    parser = argparse.ArgumentParser(
        description="Retrieve and save OddsPapi fixture scores."
    )

    parser.add_argument(
        "--fixtureId",
        required=True,
        help="Fixture ID."
    )

    args = parser.parse_args()

    scores = get_scores(args.fixtureId)

    output_file = save_scores(args.fixtureId, scores)

    print(f"Scores saved: {output_file}")


if __name__ == "__main__":
    main()