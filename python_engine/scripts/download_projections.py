import csv
import requests
from bs4 import BeautifulSoup
from python_engine.paths import CBS_PROJECTIONS_RAW


BASE_URL = (
    "https://www.cbssports.com/fantasy/football/"
    "stats/{}/2026/season/projections/ppr/"
)

POSITIONS = [
    "QB",
    "RB",
    "WR",
    "TE",
    "K",
    "DST",
]


def get_projections(position):
    url = BASE_URL.format(position)
    response = requests.get(
        url,
        headers={
            "User-Agent": "Mozilla/5.0"
        },
        timeout=30
    )
    response.raise_for_status()
    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )
    table = soup.find("table")
    if table is None:
        raise RuntimeError(
            f"Could not find projection table for {position}"
        )
    rows = table.find_all("tr")
    players = []
    for row in rows:
        cells = row.find_all(["th", "td"])
        if not cells:
            continue
        values = [
            cell.get_text(" ", strip=True)
            for cell in cells
        ]
        players.append(values)
    return players


def main(): 
    all_players = []

    for position in POSITIONS:
        print(f"Downloading {position} projections...")
        rows = get_projections(position)
        print(f"Found {len(rows)} table rows")
        for row in rows:
            all_players.append({
                "position": position,
                "data": row
            })

    with open(
        CBS_PROJECTIONS_RAW,
        "w",
        newline=""
    ) as file:
        writer = csv.writer(file)
        writer.writerow([
            "position",
            "data"
        ])
        for player in all_players:
            writer.writerow([
                player["position"],
                player["data"]
            ])

    print()
    print(f"Total table rows downloaded: {len(all_players)}")
    print("Saved to datasets/cbs_projections_raw.csv")

if __name__ == "__main__":
    main()