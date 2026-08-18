import csv

from python_engine.utils.name_utils import normalize_name


MASTER_FILE = "python_engine/data/master_players.csv"
PROJECTION_FILE = "datasets/cbs_projections.csv"


# --------------------------------------------------
# Load data
# --------------------------------------------------

with open(MASTER_FILE, "r") as file:
    master_players = list(csv.DictReader(file))


with open(PROJECTION_FILE, "r") as file:
    projections = list(csv.DictReader(file))


# --------------------------------------------------
# Build master lookup
# --------------------------------------------------

master_by_full_key = {}

for player in master_players:

    key = (
        normalize_name(player["name"]),
        player["team"],
        player["position"]
    )

    master_by_full_key[key] = player


# --------------------------------------------------
# Find CBS projections that don't match
# --------------------------------------------------

unmatched = []


for player in projections:

    key = (
        normalize_name(player["name"]),
        player["team"],
        player["position"]
    )

    if key not in master_by_full_key:

        unmatched.append(player)


# --------------------------------------------------
# Print results
# --------------------------------------------------

print(
    f"CBS projections: {len(projections)}"
)

print(
    f"Unmatched projections: {len(unmatched)}"
)

print()

print("Unmatched CBS players:")

for player in unmatched:

    print(
        f"{player['name']} | "
        f"{player['team']} | "
        f"{player['position']} | "
        f"{player['fantasy_points']} PPR"
    )