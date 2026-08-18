import csv


MASTER_FILE = "python_engine/data/master_players.csv"
PROJECTION_FILE = "datasets/cbs_projections.csv"


with open(MASTER_FILE, "r") as file:
    master_players = list(csv.DictReader(file))


with open(PROJECTION_FILE, "r") as file:
    projections = list(csv.DictReader(file))


master_names = {
    player["name"].lower().strip()
    for player in master_players
}

projection_names = {
    player["name"].lower().strip()
    for player in projections
}


print("MASTER PLAYERS:", len(master_players))
print("CBS PROJECTIONS:", len(projections))

print("\nCBS players with no exact name match in master:")

count = 0

for player in projections:

    name = player["name"].lower().strip()

    if name not in master_names:

        print(
            player["name"],
            "|",
            player["team"],
            "|",
            player["position"]
        )

        count += 1

        if count >= 30:
            break