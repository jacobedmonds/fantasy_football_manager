import ast
import csv
import re
from python_engine.paths import (
    CBS_PROJECTIONS,
    CBS_PROJECTIONS_RAW,
)

INPUT_FILE = CBS_PROJECTIONS_RAW
OUTPUT_FILE = CBS_PROJECTIONS

DEFENSE_TEAM_MAP = {
    "Arizona": "ARI",
    "Atlanta": "ATL",
    "Baltimore": "BAL",
    "Buffalo": "BUF",
    "Carolina": "CAR",
    "Chicago": "CHI",
    "Cincinnati": "CIN",
    "Cleveland": "CLE",
    "Dallas": "DAL",
    "Denver": "DEN",
    "Detroit": "DET",
    "Green Bay": "GB",
    "Houston": "HOU",
    "Indianapolis": "IND",
    "Jacksonville": "JAX",
    "Kansas City": "KC",
    "Las Vegas": "LV",
    "L.A. Chargers": "LAC",
    "L.A. Rams": "LAR",
    "Miami": "MIA",
    "Minnesota": "MIN",
    "New England": "NE",
    "New Orleans": "NO",
    "N.Y. Giants": "NYG",
    "N.Y. Jets": "NYJ",
    "Philadelphia": "PHI",
    "Pittsburgh": "PIT",
    "San Francisco": "SF",
    "Seattle": "SEA",
    "Tampa Bay": "TB",
    "Tennessee": "TEN",
    "Washington": "WAS",
}

def parse_number(value):
    if value in {
        "",
        "-",
        "—",
        None,
    }:
        return 0.0
    return float(
        str(value).replace(",", "")
    )

def parse_player_name(player_string, position):
    pattern = rf"^.*?\s{position}\s([A-Z]{{2,3}})\s(.+?)\s{position}\s\1$"
    match = re.match(pattern, player_string)
    if match:
        team = match.group(1)
        name = match.group(2)
        return name.strip(), team
    return None, None


def main():
    cleaned_players = []

    with open(INPUT_FILE, "r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            position = row["position"]
            values = ast.literal_eval(row["data"])
            # Skip headers
            if not values:
                continue
            if values[0] in [
                "",
                "Player",
                "Team",
            ]:
                continue


            player_string = values[0]
            # CBS includes fullbacks in the RB table.
            # They are not relevant to this draft model.
            if (re.search(
                    r"\sFB\s",
                    player_string
                )
            ):
                continue
            if position == "DST":
                team = DEFENSE_TEAM_MAP.get(
                    player_string
                )
                if team is None:
                    print(
                        f"Unknown defense team: "
                        f"{player_string}"
                    )
                    continue
                name = f"{team} Defense"
                position = "DEF"
            else:
                name, team = parse_player_name(
                    player_string,
                    position
                )
                if name is None:
                    print(
                        f"Could not parse: "
                        f"{player_string}"
                    )
                    continue

            # --------------------------------
            # Common fields
            # --------------------------------

            fantasy_points = parse_number(
                values[-2]
            )

            fantasy_ppg = parse_number(
                values[-1]
            )

            if position == "DEF":
                if fantasy_ppg > 0:
                    games = round(
                        fantasy_points
                        / fantasy_ppg
                    )
                else:
                    games = 0
            else:
                games = int(values[1])

            player = {
                "name": name,
                "team": team,
                "position": position,
                "games": games,
                "fantasy_points": fantasy_points,
                "fantasy_ppg": fantasy_ppg,
            }

            # --------------------------------
            # QB
            # --------------------------------

            if position == "QB":
                player.update({
                    "pass_attempts": int(values[2]),
                    "pass_completions": int(values[3]),
                    "pass_yards": int(values[4]),
                    "pass_yards_per_game": float(values[5]),
                    "pass_td": int(values[6]),
                    "interceptions": int(values[7]),
                    "passer_rating": float(values[8]),
                    "rush_attempts": int(values[9]),
                    "rush_yards": int(values[10]),
                    "rush_avg": float(values[11]),
                    "rush_td": int(values[12]),
                    "receptions": "",
                    "rec_yards": "",
                    "rec_td": "",
                    "targets": "",
                    "fumbles_lost": int(values[13])
                })

            # --------------------------------
            # RB
            # --------------------------------

            elif position == "RB":
                player.update({
                    "pass_attempts": "",
                    "pass_completions": "",
                    "pass_yards": "",
                    "pass_yards_per_game": "",
                    "pass_td": "",
                    "interceptions": "",
                    "passer_rating": "",
                    "rush_attempts": int(values[2]),
                    "rush_yards": int(values[3]),
                    "rush_avg": float(values[4]),
                    "rush_td": int(values[5]),
                    "targets": int(values[6]),
                    "receptions": int(values[7]),
                    "rec_yards": int(values[8]),
                    "rec_yards_per_game": float(values[9]),
                    "rec_avg": float(values[10]),
                    "rec_td": int(values[11]),
                    "fumbles_lost": int(values[12])
                })

            # --------------------------------
            # WR / TE
            # --------------------------------

            elif position in ["WR", "TE"]:
                player.update({
                    "pass_attempts": "",
                    "pass_completions": "",
                    "pass_yards": "",
                    "pass_yards_per_game": "",
                    "pass_td": "",
                    "interceptions": "",
                    "passer_rating": "",
                    "targets": int(values[2]),
                    "receptions": int(values[3]),
                    "rec_yards": int(values[4]),
                    "rec_yards_per_game": float(values[5]),
                    "rec_avg": float(values[6]),
                    "rec_td": int(values[7]),
                })

                if position == "WR":
                    player.update({
                        "rush_attempts": int(values[8]),
                        "rush_yards": int(values[9]),
                        "rush_avg": float(values[10]),
                        "rush_td": int(values[11]),
                        "fumbles_lost": int(values[12])
                    })
                else:
                    player.update({
                        "rush_attempts": "",
                        "rush_yards": "",
                        "rush_avg": "",
                        "rush_td": "",
                        "fumbles_lost": int(values[8])
                    })
            # --------------------------------
            # Kicker
            # --------------------------------

            elif position == "K":
                player.update({
                    "fg_made":
                        parse_number(values[2]),
                    "fg_attempts":
                        parse_number(values[3]),
                    "fg_made_0_19":
                        parse_number(values[5]),
                    "fg_attempts_0_19":
                        parse_number(values[6]),
                    "fg_made_20_29":
                        parse_number(values[7]),
                    "fg_attempts_20_29":
                        parse_number(values[8]),
                    "fg_made_30_39":
                        parse_number(values[9]),
                    "fg_attempts_30_39":
                        parse_number(values[10]),
                    "fg_made_40_49":
                        parse_number(values[11]),
                    "fg_attempts_40_49":
                        parse_number(values[12]),
                    "fg_made_50_plus":
                        parse_number(values[13]),
                    "fg_attempts_50_plus":
                        parse_number(values[14]),
                    "extra_points_made":
                        parse_number(values[15]),
                    "extra_points_attempted":
                        parse_number(values[16]),
                })

            # --------------------------------
            # Defense
            # --------------------------------

            elif position == "DEF":
                player.update({
                    "defense_interceptions":
                        parse_number(values[1]),

                    "safeties":
                        parse_number(values[2]),

                    "sacks":
                        parse_number(values[3]),

                    "tackles":
                        parse_number(values[4]),

                    "fumble_recoveries":
                        parse_number(values[5]),

                    "forced_fumbles":
                        parse_number(values[6]),

                    "defense_td":
                        parse_number(values[7]),

                    "points_allowed":
                        parse_number(values[8]),

                    "points_allowed_per_game":
                        parse_number(values[9]),
                })

            cleaned_players.append(player)

    # --------------------------------
    # Save
    # --------------------------------

    fieldnames = [
        "name",
        "team",
        "position",
        "games",
        "fantasy_points",
        "fantasy_ppg",
        "targets",
        "receptions",
        "rec_yards",
        "rec_yards_per_game",
        "rec_avg",
        "rec_td",
        "rush_attempts",
        "rush_yards",
        "rush_avg",
        "rush_td",
        "pass_attempts",
        "pass_completions",
        "pass_yards",
        "pass_yards_per_game",
        "pass_td",
        "interceptions",
        "passer_rating",
        "fumbles_lost",
        "fg_made",
        "fg_attempts",
        "fg_made_0_19",
        "fg_attempts_0_19",
        "fg_made_20_29",
        "fg_attempts_20_29",
        "fg_made_30_39",
        "fg_attempts_30_39",
        "fg_made_40_49",
        "fg_attempts_40_49",
        "fg_made_50_plus",
        "fg_attempts_50_plus",
        "extra_points_made",
        "extra_points_attempted",
        "defense_interceptions",
        "safeties",
        "sacks",
        "tackles",
        "fumble_recoveries",
        "forced_fumbles",
        "defense_td",
        "points_allowed",
        "points_allowed_per_game",
    ]


    with open(
        OUTPUT_FILE,
        "w",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )
        writer.writeheader()
        writer.writerows(cleaned_players)


    print(f"Cleaned {len(cleaned_players)} players")
    print(f"Saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()