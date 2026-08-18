import json

import requests

from python_engine.paths import PLAYERS_JSON, ensure_directories


SLEEPER_PLAYERS_URL = "https://api.sleeper.app/v1/players/nfl"


def main():

    ensure_directories()

    response = requests.get(
        SLEEPER_PLAYERS_URL,
        timeout=30
    )

    response.raise_for_status()

    players = response.json()

    print(
        f"Downloaded {len(players)} Sleeper players"
    )

    with open(
        PLAYERS_JSON,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            players,
            file,
            indent=2
        )

    print(
        f"Saved to {PLAYERS_JSON}"
    )

    return len(players)


if __name__ == "__main__":
    main()