import json

with open("python-engine/data/players.json", "r") as file:
    players = json.load(file)

print(f"Total players: {len(players)}")

# Show the first 5 player records
for player_id, player in list(players.items())[:5]:
    print("\nPlayer ID:", player_id)
    print(player)
