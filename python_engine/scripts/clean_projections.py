import ast
import csv
import re
from python_engine.paths import (
    CBS_PROJECTIONS,
    CBS_PROJECTIONS_RAW,
)

INPUT_FILE = CBS_PROJECTIONS_RAW
OUTPUT_FILE = CBS_PROJECTIONS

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
            if values[0] in ["", "Player"]:
                continue
            player_string = values[0]
            name, team = parse_player_name(
                player_string,
                position
            )
            if name is None:
                print(f"Could not parse: {player_string}")
                continue

            # --------------------------------
            # Common fields
            # --------------------------------

            player = {
                "name": name,
                "team": team,
                "position": position,
                "games": int(values[1]),
                "fantasy_points": float(values[-2]),
                "fantasy_ppg": float(values[-1])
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
        "fumbles_lost"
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