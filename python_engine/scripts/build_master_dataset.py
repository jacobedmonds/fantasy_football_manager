import csv
import re
from python_engine.utils.name_utils import normalize_name  # type: ignore

with open("python_engine/data/players.csv", "r") as file:
    sleeper_players = list(csv.DictReader(file))

with open("datasets/adp_clean.csv", "r") as file:
    adp_players = list(csv.DictReader(file))

sleeper_lookup = {}
for player in sleeper_players:
    key = (
        normalize_name(player["name"]),
        player["position"],
        player["team"]
    )
    sleeper_lookup[key] = player


master_players = []
matched = 0
unmatched = 0
for adp_player in adp_players:
    key = (
        normalize_name(adp_player["name"]),
        adp_player["position"],
        adp_player["team"]
    )
    sleeper_player = sleeper_lookup.get(key)
    if sleeper_player:
        matched += 1
        master_players.append({
            "player_id": sleeper_player["player_id"],
            "name": sleeper_player["name"],
            "team": sleeper_player["team"],
            "position": sleeper_player["position"],
            "status": sleeper_player["status"],
            "active": sleeper_player["active"],
            "consensus_adp": adp_player["consensus_adp"],
            "sleeper_adp": adp_player["sleeper_adp"],
            "position_rank": adp_player["position_rank"],
            "bye": adp_player["bye"]
        })
    else:
        unmatched += 1


with open("python_engine/data/master_players.csv", "w", newline="") as file:
    fieldnames = [
        "player_id",
        "name",
        "team",
        "position",
        "status",
        "active",
        "consensus_adp",
        "sleeper_adp",
        "position_rank",
        "bye"
    ]
    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )
    writer.writeheader()
    writer.writerows(master_players)


print()
print(f"Matched: {matched}")
print(f"Unmatched: {unmatched}")
print()
print(f"Master dataset contains {len(master_players)} players.")