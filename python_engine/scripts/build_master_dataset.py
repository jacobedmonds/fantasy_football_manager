import csv
from python_engine.paths import (
    ADP_CLEAN,
    MASTER_PLAYERS,
    PLAYERS_CSV,
)
from python_engine.utils.name_utils import normalize_name


# --------------------------------------------------
# File locations
# --------------------------------------------------

SLEEPER_FILE = PLAYERS_CSV
ADP_FILE = ADP_CLEAN
OUTPUT_FILE = MASTER_PLAYERS

def main():
    # --------------------------------------------------
    # Load Sleeper players
    # --------------------------------------------------

    with open(SLEEPER_FILE, "r") as file:
        sleeper_players = list(csv.DictReader(file))


    # --------------------------------------------------
    # Load FantasyPros ADP
    # --------------------------------------------------

    with open(ADP_FILE, "r") as file:
        adp_players = list(csv.DictReader(file))


    # --------------------------------------------------
    # Build Sleeper lookup dictionaries
    # --------------------------------------------------

    sleeper_by_full_key = {}
    sleeper_by_name_position = {}
    sleeper_by_name = {}


    for player in sleeper_players:

        name = normalize_name(player["name"])
        position = player["position"]
        team = player["team"]

        # ----------------------------------------------
        # Name + position + team
        # ----------------------------------------------

        full_key = (
            name,
            position,
            team
        )

        sleeper_by_full_key.setdefault(
            full_key,
            []
        ).append(player)

        # ----------------------------------------------
        # Name + position
        # ----------------------------------------------

        position_key = (
            name,
            position
        )

        sleeper_by_name_position.setdefault(
            position_key,
            []
        ).append(player)

        # ----------------------------------------------
        # Name only
        # ----------------------------------------------

        sleeper_by_name.setdefault(
            name,
            []
        ).append(player)


    # --------------------------------------------------
    # Match FantasyPros players to Sleeper players
    # --------------------------------------------------

    matched = []
    unmatched = []

    match_methods = {
        "full": 0,
        "name_position": 0,
        "name_only": 0
    }


    for adp_player in adp_players:

        name = normalize_name(
            adp_player["name"]
        )

        position = adp_player["position"]
        team = adp_player["team"]

        sleeper_player = None
        match_method = None

        # ==============================================
        # 1. Exact name + position + team
        # ==============================================

        full_key = (
            name,
            position,
            team
        )

        candidates = sleeper_by_full_key.get(
            full_key,
            []
        )

        if len(candidates) == 1:

            sleeper_player = candidates[0]
            match_method = "full"

            match_methods["full"] += 1

        # ==============================================
        # 2. Exact name + position
        # ==============================================

        if sleeper_player is None:

            position_key = (
                name,
                position
            )

            candidates = sleeper_by_name_position.get(
                position_key,
                []
            )

            # Only accept if there is exactly one candidate.
            if len(candidates) == 1:

                sleeper_player = candidates[0]
                match_method = "name_position"

                match_methods["name_position"] += 1

        # ==============================================
        # 3. Unique name only
        # ==============================================

        if sleeper_player is None:

            candidates = sleeper_by_name.get(
                name,
                []
            )

            # Only accept if the name is unique.
            if len(candidates) == 1:

                sleeper_player = candidates[0]
                match_method = "name_only"

                match_methods["name_only"] += 1

        # ==============================================
        # Build matched player
        # ==============================================

        if sleeper_player:

            matched.append({

                "player_id":
                    sleeper_player["player_id"],

                "name":
                    adp_player["name"],

                "team":
                    adp_player["team"],

                "position":
                    adp_player["position"],

                "status":
                    sleeper_player["status"],

                "active":
                    sleeper_player["active"],

                "age":
                    sleeper_player["age"],

                "years_exp":
                    sleeper_player["years_exp"],

                "depth_chart_position":
                    sleeper_player[
                        "depth_chart_position"
                    ],

                "depth_chart_order":
                    sleeper_player[
                        "depth_chart_order"
                    ],

                "injury_status":
                    sleeper_player["injury_status"],

                "consensus_adp":
                    adp_player["consensus_adp"],

                "sleeper_adp":
                    adp_player["sleeper_adp"],

                "position_rank":
                    adp_player["position_rank"],

                "bye":
                    adp_player["bye"],

                "match_method":
                    match_method

            })

        # ==============================================
        # No match
        # ==============================================

        else:

            unmatched.append(adp_player)


    # --------------------------------------------------
    # Add team defenses from Sleeper
    # --------------------------------------------------

    existing_player_ids = {
        player["player_id"]
        for player in matched
    }

    defenses_added = 0

    for sleeper_player in sleeper_players:
        if sleeper_player["position"] != "DEF":
            continue

        player_id = sleeper_player["player_id"]

        if player_id in existing_player_ids:
            continue

        team = sleeper_player["team"]

        matched.append({
            "player_id": player_id,
            "name": f"{team} Defense",
            "team": team,
            "position": "DEF",
            "status": sleeper_player["status"],
            "active": sleeper_player["active"],
            "age": sleeper_player["age"],
            "years_exp": (
                sleeper_player["years_exp"]
            ),
            "depth_chart_position": (
                sleeper_player[
                    "depth_chart_position"
                ]
            ),
            "depth_chart_order": (
                sleeper_player[
                    "depth_chart_order"
                ]
            ),
            "injury_status": (
                sleeper_player["injury_status"]
            ),
            "consensus_adp": "",
            "sleeper_adp": "",
            "position_rank": "",
            "bye": "",
            "match_method": "sleeper_defense",
        })

        existing_player_ids.add(player_id)
        defenses_added += 1


    # --------------------------------------------------
    # Save master dataset
    # --------------------------------------------------

    fieldnames = [
        "player_id",
        "name",
        "team",
        "position",
        "status",
        "active",
        "age",
        "years_exp",
        "depth_chart_position",
        "depth_chart_order",
        "injury_status",
        "consensus_adp",
        "sleeper_adp",
        "position_rank",
        "bye",
        "match_method"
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

        writer.writerows(matched)


    # --------------------------------------------------
    # Print results
    # --------------------------------------------------

    print()
    print(f"FantasyPros ADP players: {len(adp_players)}")
    print(f"Sleeper players: {len(sleeper_players)}")

    print()

    print(f"Matched: {len(matched)}")
    print(f"Unmatched: {len(unmatched)}")

    print(
        f"Defenses added from Sleeper: "
        f"{defenses_added}"
    )

    print()

    print("Match methods:")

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
        f"Master dataset contains "
        f"{len(matched)} players."
    )

    print(
        f"Saved to {OUTPUT_FILE}"
    )

if __name__ == "__main__":
    main()