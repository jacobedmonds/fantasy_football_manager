import csv
from python_engine.paths import (
    CBS_PROJECTIONS,
    FINAL_DATASET,
    MASTER_PLAYERS,
)
from python_engine.utils.name_utils import normalize_name
from python_engine.analytics.calculate_fantasy_points import (
    calculate_fantasy_points,
)

MASTER_FILE = MASTER_PLAYERS
PROJECTION_FILE = CBS_PROJECTIONS
OUTPUT_FILE = FINAL_DATASET

PROJECTION_STATS = [
    "pass_yards",
    "pass_td",
    "interceptions",
    "rush_yards",
    "rush_td",
    "targets",
    "receptions",
    "rec_yards",
    "rec_td",
    "fumbles_lost",
]


def main():
    # --------------------------------------------------
    # Load master players
    # --------------------------------------------------

    with open(MASTER_FILE, "r") as file:
        master_players = list(
            csv.DictReader(file)
        )

    # --------------------------------------------------
    # Load CBS projections
    # --------------------------------------------------

    with open(PROJECTION_FILE, "r") as file:
        projections = list(
            csv.DictReader(file)
        )

    # --------------------------------------------------
    # Build projection lookup dictionaries
    # --------------------------------------------------

    projection_by_full_key = {}
    projection_by_name_position = {}
    projection_by_name = {}

    for player in projections:
        name = normalize_name(
            player["name"]
        )
        team = player["team"]
        position = player["position"]
        # Name + team + position
        full_key = (
            name,
            team,
            position
        )
        projection_by_full_key.setdefault(
            full_key,
            []
        ).append(player)
        # Name + position
        position_key = (
            name,
            position
        )
        projection_by_name_position.setdefault(
            position_key,
            []
        ).append(player)
        # Name only
        projection_by_name.setdefault(
            name,
            []
        ).append(player)

    # --------------------------------------------------
    # Match projections
    # --------------------------------------------------

    merged_players = []
    matched = 0
    unmatched = 0
    match_methods = {
        "full": 0,
        "name_position": 0,
        "name_only": 0
    }

    for player in master_players:
        name = normalize_name(
            player["name"]
        )
        team = player["team"]
        position = player["position"]
        projection = None
        match_method = None

        # ==============================================
        # 1. Name + team + position
        # ==============================================

        full_key = (
            name,
            team,
            position
        )
        candidates = projection_by_full_key.get(
            full_key,
            []
        )
        if len(candidates) == 1:
            projection = candidates[0]
            match_method = "full"
            match_methods["full"] += 1

        # ==============================================
        # 2. Name + position
        # ==============================================

        if projection is None:
            position_key = (
                name,
                position
            )
            candidates = projection_by_name_position.get(
                position_key,
                []
            )
            if len(candidates) == 1:
                projection = candidates[0]
                match_method = "name_position"
                match_methods["name_position"] += 1

        # ==============================================
        # 3. Unique name
        # ==============================================

        if projection is None:
            candidates = projection_by_name.get(
                name,
                []
            )
            if len(candidates) == 1:
                projection = candidates[0]
                match_method = "name_only"
                match_methods["name_only"] += 1

        # ==============================================
        # Add projection data
        # ==============================================

        merged_player = player.copy()
        if projection:
            matched += 1
            projected_games = float(
                projection["games"]
            )
            custom_fantasy_points = (
                calculate_fantasy_points(projection)
            )
            merged_player["projected_games"] = (
                projection["games"]
            )

            # CBS's published fantasy-point calculation
            merged_player["cbs_fantasy_points"] = (
                projection["fantasy_points"]
            )
            merged_player["cbs_fantasy_ppg"] = (
                projection["fantasy_ppg"]
            )

            # Hypebeast INC. league-specific calculation
            merged_player["projected_fantasy_points"] = (
                custom_fantasy_points
            )
            if projected_games > 0:
                merged_player["projected_fantasy_ppg"] = round(
                    custom_fantasy_points / projected_games,
                    1
                )
            else:
                merged_player["projected_fantasy_ppg"] = ""

            for stat in PROJECTION_STATS:
                merged_player[f"projected_{stat}"] = (
                    projection.get(stat, "")
                )

            merged_player["projection_match_method"] = (
                match_method
            )
            merged_player["has_projection"] = True
        else:
            unmatched += 1
            merged_player["projected_games"] = ""
            merged_player["cbs_fantasy_points"] = ""
            merged_player["cbs_fantasy_ppg"] = ""
            merged_player["projected_fantasy_points"] = ""
            merged_player["projected_fantasy_ppg"] = ""
            for stat in PROJECTION_STATS:
                merged_player[f"projected_{stat}"] = ""
            merged_player["projection_match_method"] = ""
            merged_player["has_projection"] = False

        merged_players.append(
            merged_player
        )


    # --------------------------------------------------
    # Save merged dataset
    # --------------------------------------------------

    fieldnames = list(
        merged_players[0].keys()
    )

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
        writer.writerows(
            merged_players
        )


    # --------------------------------------------------
    # Results
    # --------------------------------------------------

    print()
    print(f"Master players: {len(master_players)}")
    print(f"Projection players: {len(projections)}")
    print()
    print(f"Matched: {matched}")

    print(f"Unmatched: {unmatched}")
    print()
    print("Projection match methods:")
    print(
        f"  Name + team + position: "
        f"{match_methods['full']}"
    )
    print(
        f"  Name + position: "
        f"{match_methods['name_position']}"
    )
    print(
        f"  Unique name only: "
        f"{match_methods['name_only']}"
    )
    print()
    print(
        f"Saved to {OUTPUT_FILE}"
    )

if __name__ == "__main__":
    main()