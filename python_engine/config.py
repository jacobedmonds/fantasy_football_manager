import json
from python_engine.paths import LEAGUE_SETTINGS

# ==========================================
# League Configuration
# ==========================================

LEAGUE_NAME = "Fantasy League"
NUM_TEAMS = 10


# ==========================================
# Starting Roster
# ==========================================

STARTERS = {
    "QB": 1,
    "RB": 2,
    "WR": 2,
    "TE": 1,
    "FLEX": 1,
    "K": 1,
    "DEF": 1,
}

BENCH_SPOTS = 5
IR_SPOTS = 1
# Expected average bench construction per team.
# These values must add up to BENCH_SPOTS.
BENCH_DISTRIBUTION = {
    "QB": 0.5,
    "RB": 2.25,
    "WR": 2.0,
    "TE": 0.25,
}

# ==========================================
# FLEX Eligibility
# ==========================================

FLEX_POSITIONS = {
    "RB",
    "WR",
    "TE",
}


# ==========================================
# Scoring
# ==========================================

SCORING = {

    # Passing
    "pass_yards_per_point": 25,
    "pass_td": 4,
    "interception": -1,
    "two_point_conversion": 2,

    # Rushing
    "rush_yards_per_point": 10,
    "rush_td": 6,

    # Receiving
    "receptions": 1.0,
    "rec_yards_per_point": 10,
    "rec_td": 6,

    # Fumbles
    "fumble_lost": -2,

    # Kicking
    "fg_made_0_19": 3,
    "fg_made_20_29": 3,
    "fg_made_30_39": 3,
    "fg_made_40_49": 4,
    "fg_made_50_plus": 5,
    "extra_point_made": 1,
    "extra_point_missed": -1,
    "fg_missed": -1,

    # Defense
    "defense_td": 6,

    "pts_allowed_0": 10,
    "pts_allowed_1_6": 7,
    "pts_allowed_7_13": 4,
    "pts_allowed_14_20": 1,
    "pts_allowed_21_27": 0,
    "pts_allowed_28_34": -1,
    "pts_allowed_35_plus": -4,

    "sack": 1,
    "defense_interception": 2,
    "fumble_recovery": 2,
    "safety": 2,
    "forced_fumble": 1,
    "blocked_kick": 2,

    # Special Teams
    "special_teams_td": 6,
    "special_teams_forced_fumble": 1,
    "special_teams_fumble_recovery": 1,

    # Special Teams Player
    "special_teams_player_td": 6,
    "special_teams_player_forced_fumble": 1,
    "special_teams_player_fumble_recovery": 1,
}

def league_settings():
    return {
        "league_name": LEAGUE_NAME,
        "number_of_teams": NUM_TEAMS,
        "starters": dict(STARTERS),
        "bench_spots": BENCH_SPOTS,
        "ir_spots": IR_SPOTS,
        "flex_positions": sorted(FLEX_POSITIONS),
    }


def apply_league_settings(settings):
    global LEAGUE_NAME
    global NUM_TEAMS
    global BENCH_SPOTS
    global IR_SPOTS

    LEAGUE_NAME = settings["league_name"]
    NUM_TEAMS = settings["number_of_teams"]
    BENCH_SPOTS = settings["bench_spots"]
    IR_SPOTS = settings["ir_spots"]

    STARTERS.clear()
    STARTERS.update(settings["starters"])

    FLEX_POSITIONS.clear()
    FLEX_POSITIONS.update(
        settings["flex_positions"]
    )


def save_league_settings(settings):
    LEAGUE_SETTINGS.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(
        LEAGUE_SETTINGS,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            settings,
            file,
            indent=2,
        )

    apply_league_settings(settings)


if LEAGUE_SETTINGS.exists():
    with open(
        LEAGUE_SETTINGS,
        "r",
        encoding="utf-8",
    ) as file:
        apply_league_settings(
            json.load(file)
        )