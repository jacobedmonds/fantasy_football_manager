from python_engine.config import SCORING

def get_stat(player, stat_name):
    value = player.get(stat_name, 0)
    if value in ("", None):
        return 0.0
    return float(value)

def calculate_kicker_points(player):
    field_goals_missed = max(
        0,
        get_stat(player, "fg_attempts")
        - get_stat(player, "fg_made")
    )
    extra_points_missed = max(
        0,
        get_stat(
            player,
            "extra_points_attempted"
        )
        - get_stat(
            player,
            "extra_points_made"
        )
    )
    points = 0.0
    points += (
        get_stat(player, "fg_made_0_19")
        * SCORING["fg_made_0_19"]
    )
    points += (
        get_stat(player, "fg_made_20_29")
        * SCORING["fg_made_20_29"]
    )
    points += (
        get_stat(player, "fg_made_30_39")
        * SCORING["fg_made_30_39"]
    )
    points += (
        get_stat(player, "fg_made_40_49")
        * SCORING["fg_made_40_49"]
    )
    points += (
        get_stat(player, "fg_made_50_plus")
        * SCORING["fg_made_50_plus"]
    )
    points += (
        field_goals_missed
        * SCORING["fg_missed"]
    )
    points += (
        get_stat(player, "extra_points_made")
        * SCORING["extra_point_made"]
    )
    points += (
        extra_points_missed
        * SCORING["extra_point_missed"]
    )
    return round(points, 1)

def points_allowed_score(
    points_allowed_per_game
):
    if points_allowed_per_game <= 0:
        return SCORING["pts_allowed_0"]

    if points_allowed_per_game <= 6:
        return SCORING["pts_allowed_1_6"]

    if points_allowed_per_game <= 13:
        return SCORING["pts_allowed_7_13"]

    if points_allowed_per_game <= 20:
        return SCORING["pts_allowed_14_20"]

    if points_allowed_per_game <= 27:
        return SCORING["pts_allowed_21_27"]

    if points_allowed_per_game <= 34:
        return SCORING["pts_allowed_28_34"]

    return SCORING["pts_allowed_35_plus"]


def calculate_defense_points(player):
    games = get_stat(
        player,
        "games"
    )
    average_points_allowed = get_stat(
        player,
        "points_allowed_per_game"
    )
    estimated_points_allowed_score = (
        points_allowed_score(
            average_points_allowed
        )
        * games
    )
    points = 0.0
    points += (
        get_stat(
            player,
            "defense_interceptions"
        )
        * SCORING[
            "defense_interception"
        ]
    )
    points += (
        get_stat(player, "safeties")
        * SCORING["safety"]
    )
    points += (
        get_stat(player, "sacks")
        * SCORING["sack"]
    )
    points += (
        get_stat(
            player,
            "fumble_recoveries"
        )
        * SCORING["fumble_recovery"]
    )
    points += (
        get_stat(
            player,
            "forced_fumbles"
        )
        * SCORING["forced_fumble"]
    )
    points += (
        get_stat(player, "defense_td")
        * SCORING["defense_td"]
    )
    points += estimated_points_allowed_score
    return round(points, 1)

def calculate_fantasy_points(player):
    position = player.get("position")

    if player.get("position") == "K":
        return calculate_kicker_points(player)
    if position == "DEF":
        return calculate_defense_points(player)
    
    points = 0.0
    # Passing
    points += (
        get_stat(player, "pass_yards")
        / SCORING["pass_yards_per_point"]
    )
    points += (
        get_stat(player, "pass_td")
        * SCORING["pass_td"]
    )
    points += (
        get_stat(player, "interceptions")
        * SCORING["interception"]
    )
    # Rushing
    points += (
        get_stat(player, "rush_yards")
        / SCORING["rush_yards_per_point"]
    )
    points += (
        get_stat(player, "rush_td")
        * SCORING["rush_td"]
    )
    # Receiving
    points += (
        get_stat(player, "receptions")
        * SCORING["receptions"]
    )
    points += (
        get_stat(player, "rec_yards")
        / SCORING["rec_yards_per_point"]
    )
    points += (
        get_stat(player, "rec_td")
        * SCORING["rec_td"]
    )
    # Fumbles
    points += (
        get_stat(player, "fumbles_lost")
        * SCORING["fumble_lost"]
    )

    return round(points, 1)