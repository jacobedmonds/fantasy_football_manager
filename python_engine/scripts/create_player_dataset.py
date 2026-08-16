import json
import csv
 
FANTASY_POSITIONS = {"QB", "RB", "WR", "TE", "K", "DEF"}

with open("python_engine/data/players.json", "r") as file:
    players = json.load(file)

fantasy_players = []

for player_id, player in players.items():
    fantasy_positions = player.get("fantasy_positions") or []

    # Keep only fantasy-relevant positions
    relevant_positions = [
        position
        for position in fantasy_positions
        if position in FANTASY_POSITIONS
    ]
    if not relevant_positions:
        continue

    fantasy_players.append({
        "player_id": player_id,
        "name": player.get("full_name"),
        "position": relevant_positions[0],
        "team": player.get("team"),
        "status": player.get("status"),
        "active": player.get("active"),
        "age": player.get("age"),
        "years_exp": player.get("years_exp"),
        "depth_chart_position": player.get("depth_chart_position"),
        "depth_chart_order": player.get("depth_chart_order"),
        "injury_status": player.get("injury_status"),
    })

with open("python_engine/data/players.csv", "w", newline="") as file:
    fieldnames = [
        "player_id",
        "name",
        "position",
        "team",
        "status",
        "active",
        "age",
        "years_exp",
        "depth_chart_position",
        "depth_chart_order",
        "injury_status"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(fantasy_players)

print(f"Raw players: {len(players)}")
print(f"Fantasy players: {len(fantasy_players)}")
print("Saved to data/players.csv")