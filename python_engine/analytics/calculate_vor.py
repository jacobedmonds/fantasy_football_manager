import csv

from python_engine.config import (
    BENCH_DISTRIBUTION,
    BENCH_SPOTS,
    FLEX_POSITIONS,
    NUM_TEAMS,
    STARTERS,
)
from python_engine.paths import (
    FINAL_DATASET,
    PLAYER_VALUES,
)


ANALYZED_POSITIONS = {
    "QB",
    "RB",
    "WR",
    "TE",
}

SPECIAL_TEAMS_POSITIONS = {
    "K",
    "DEF",
}

TIER_GAP_PERCENT = 0.05

TOTAL_ROSTER_SPOTS = (
    sum(STARTERS.values())
    + BENCH_SPOTS
)

TOTAL_DRAFT_PICKS = (
    NUM_TEAMS
    * TOTAL_ROSTER_SPOTS
)


def projected_points(player):
    value = player.get(
        "projected_fantasy_points",
        ""
    )
    if value in ("", None):
        return None
    return float(value)


def has_projection(player):
    return (
        player.get("has_projection") == "True"
        and projected_points(player) is not None
    )


def main():
    with open(
        FINAL_DATASET,
        "r",
        encoding="utf-8"
    ) as file:
        players = list(
            csv.DictReader(file)
        )
    projected_players = [
        player
        for player in players
        if (
            player["position"] in ANALYZED_POSITIONS
            and has_projection(player)
        )
    ]

    # Sort every position from highest to lowest projection.
    players_by_position = {}

    for position in ANALYZED_POSITIONS:
        position_players = [
            player
            for player in projected_players
            if player["position"] == position
        ]
        players_by_position[position] = sorted(
            position_players,
            key=projected_points,
            reverse=True
        )

    # Select players filling mandatory starting positions.
    mandatory_starters = []
    mandatory_player_ids = set()

    for position in ANALYZED_POSITIONS:
        required = (
            NUM_TEAMS
            * STARTERS[position]
        )
        selected = (
            players_by_position[position][:required]
        )
        mandatory_starters.extend(selected)
        for player in selected:
            mandatory_player_ids.add(
                player["player_id"]
            )

    # Find remaining FLEX-eligible players.
    flex_candidates = [
        player
        for player in projected_players
        if (
            player["position"] in FLEX_POSITIONS
            and player["player_id"]
            not in mandatory_player_ids
        )
    ]

    flex_candidates.sort(
        key=projected_points,
        reverse=True
    )

    total_flex_spots = (
        NUM_TEAMS
        * STARTERS["FLEX"]
    )

    selected_flex_players = (
        flex_candidates[:total_flex_spots]
    )

    # Combine mandatory and FLEX starters.
    expected_starters = (
        mandatory_starters
        + selected_flex_players
    )

    # Track all players already assigned
    # to a starting position.
    starter_player_ids = {
        player["player_id"]
        for player in expected_starters
    }

    expected_bench_players = []

    for position in ANALYZED_POSITIONS:
        bench_spots_at_position = round(
            NUM_TEAMS
            * BENCH_DISTRIBUTION[position]
        )

        available_at_position = [
            player
            for player in players_by_position[position]
            if player["player_id"]
            not in starter_player_ids
        ]

        selected_bench_players = (
            available_at_position[
                :bench_spots_at_position
            ]
        )

        expected_bench_players.extend(
            selected_bench_players
        )

    # Replacement level is now based on
    # the expected drafted player pool.
    expected_rostered_players = (
        expected_starters
        + expected_bench_players
    )

    # Calculate the lowest starter projection
    # at each position.
    replacement_levels = {}
    replacement_counts = {}

    for position in ANALYZED_POSITIONS:
        selected_at_position = [
            player
            for player in expected_rostered_players
            if player["position"] == position
        ]
        replacement_counts[position] = len(
            selected_at_position
        )
        replacement_levels[position] = min(
            projected_points(player)
            for player in selected_at_position
        )

    # Calculate VOR for every projected player.
    for player in players:
        position = player["position"]
        points = projected_points(player)
        if (
            position in replacement_levels
            and points is not None
        ):
            replacement = (
                replacement_levels[position]
            )
            player["replacement_points"] = round(
                replacement,
                1
            )
            player["vor"] = round(
                points - replacement,
                1
            )
        else:
            player["replacement_points"] = ""
            player["vor"] = ""

    # Assign model position ranks and tiers.
    for player in players:
        player["model_position_rank"] = ""
        player["tier"] = ""
        player["points_gap_above"] = ""

    for position in ANALYZED_POSITIONS:
        draftable_position_players = [
            player
            for player in players
            if (
                player["position"] == position
                and player["vor"] != ""
                and float(player["vor"]) >= 0
            )
        ]

        draftable_position_players.sort(
            key=lambda player: float(
                player[
                    "projected_fantasy_points"
                ]
            ),
            reverse=True
        )

        tier_threshold = (
            replacement_levels[position]
            * TIER_GAP_PERCENT
        )

        current_tier = 1
        previous_points = None

        for position_rank, player in enumerate(
            draftable_position_players,
            start=1
        ):
            current_points = float(
                player[
                    "projected_fantasy_points"
                ]
            )

            if previous_points is not None:
                points_gap = (
                    previous_points
                    - current_points
                )

                if points_gap >= tier_threshold:
                    current_tier += 1

                player["points_gap_above"] = round(
                    points_gap,
                    1
                )

            player["model_position_rank"] = (
                position_rank
            )

            player["tier"] = current_tier

            previous_points = current_points

    # Calculate separate K and DEF rankings.
    special_teams_replacement_levels = {}

    for player in players:
        player["special_teams_rank"] = ""
        player[
            "special_teams_replacement_points"
        ] = ""
        player["special_teams_vor"] = ""

        player["projection_is_estimate"] = (
            player["position"] == "DEF"
            and player.get("has_projection")
            == "True"
        )

    for position in SPECIAL_TEAMS_POSITIONS:
        position_players = [
            player
            for player in players
            if (
                player["position"] == position
                and has_projection(player)
            )
        ]

        position_players.sort(
            key=projected_points,
            reverse=True
        )

        required_starters = (
            NUM_TEAMS
            * STARTERS[position]
        )

        if len(position_players) < required_starters:
            raise ValueError(
                f"Not enough projected "
                f"{position} players."
            )

        replacement_points = projected_points(
            position_players[
                required_starters - 1
            ]
        )

        special_teams_replacement_levels[
            position
        ] = replacement_points

        for rank, player in enumerate(
            position_players,
            start=1
        ):
            points = projected_points(player)

            player["special_teams_rank"] = rank

            player[
                "special_teams_replacement_points"
            ] = round(
                replacement_points,
                1
            )

            player["special_teams_vor"] = round(
                points - replacement_points,
                1
            )

    # Rank projected players by VOR.
    ranked_players = [
        player
        for player in players
        if player["vor"] != ""
    ]

    ranked_players.sort(
        key=lambda player: float(player["vor"]),
        reverse=True
    )

    for rank, player in enumerate(
        ranked_players,
        start=1
    ):
        player["model_rank"] = rank

    for player in players:
        if "model_rank" not in player:
            player["model_rank"] = ""

    # Compare model rank with consensus ADP.
    for player in players:
        model_rank = player.get(
            "model_rank",
            ""
        )

        consensus_adp = player.get(
            "consensus_adp",
            ""
        )

        if (
            model_rank != ""
            and consensus_adp not in ("", None)
        ):
            model_rank_number = int(
                model_rank
            )

            consensus_adp_number = float(
                consensus_adp
            )

            adp_value = round(
                consensus_adp_number
                - model_rank_number,
                1
            )

            player["adp_value"] = adp_value

            # A player is draft-relevant if either
            # the market or our model places them
            # within the draftable range.
            offensive_draft_slots = sum(
                replacement_counts.values()
            )

            draft_relevant = (
                model_rank_number
                <= offensive_draft_slots
                or consensus_adp_number
                <= TOTAL_DRAFT_PICKS
            )

            player["draft_relevant"] = (
                draft_relevant
            )

            if not draft_relevant:
                player["value_label"] = (
                    "Deep player"
                )

            elif adp_value >= 15:
                player["value_label"] = (
                    "Strong value"
                )

            elif adp_value >= 5:
                player["value_label"] = (
                    "Value"
                )

            elif adp_value <= -15:
                player["value_label"] = (
                    "Major reach"
                )

            elif adp_value <= -5:
                player["value_label"] = (
                    "Reach"
                )

            else:
                player["value_label"] = (
                    "Fair value"
                )

        else:
            player["adp_value"] = ""
            player["draft_relevant"] = False
            player["value_label"] = ""

    # Flag major model-versus-market disagreements
    # for manual review.
    for player in players:
        adp_value = player.get(
            "adp_value",
            ""
        )

        draft_relevant = player.get(
            "draft_relevant",
            False
        )

        if (
            draft_relevant
            and adp_value != ""
            and abs(float(adp_value)) >= 25
        ):
            player["review_required"] = True

            if float(adp_value) > 0:
                player["review_reason"] = (
                    "Model substantially higher "
                    "than market"
                )
            else:
                player["review_reason"] = (
                    "Market substantially higher "
                    "than model"
                )

        else:
            player["review_required"] = False
            player["review_reason"] = ""

    # Save the new analytics dataset.
    fieldnames = list(players[0].keys())

    with open(
        PLAYER_VALUES,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )
        writer.writeheader()
        writer.writerows(players)

    print()
    print("Expected rostered counts:")

    for position in sorted(
        replacement_counts
    ):
        print(
            f"  {position}: "
            f"{replacement_counts[position]}"
        )

    print()
    print("Replacement levels:")

    for position in sorted(
        replacement_levels
    ):
        print(
            f"  {position}: "
            f"{replacement_levels[position]:.1f}"
        )

    print()
    print(
        f"Ranked players: "
        f"{len(ranked_players)}"
    )

    print(
        f"Saved to {PLAYER_VALUES}"
    )

    print()
    print("Special-team replacement levels:")

    for position in sorted(
        special_teams_replacement_levels
    ):
        print(
            f"  {position}: "
            f"{special_teams_replacement_levels[position]:.1f}"
        )


if __name__ == "__main__":
    main()