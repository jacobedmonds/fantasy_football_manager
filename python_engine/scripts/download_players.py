import requests
import json

url = "https://api.sleeper.app/v1/players/nfl"

response = requests.get(url)

if response.status_code == 200:
    players = response.json()
    print(f"Downloaded {len(players)} players")

    with open("/Users/jacobedmonds/Desktop/fantasy_football_manager/python_engine/data/players.json", "w") as file:
        json.dump(players, file, indent=2)

    print("Saved player data to data/players.json")
else:
    print(f"Error: {response.status_code}")
