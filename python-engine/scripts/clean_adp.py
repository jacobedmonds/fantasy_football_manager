import csv
import re


def parse_player(player_string):
    """
    Convert:
        'Jahmyr Gibbs   DET (6)'

    into:
        name = Jahmyr Gibbs
        team = DET
        bye = 6
    """

    match = re.match(
        r"^(.*?)\s+([A-Z]{2,3})\s+\((\d+)\)$",
        player_string.strip()
    )

    if match:
        name = match.group(1).strip()
        team = match.group(2)
        bye = int(match.group(3))

        return name, team, bye

    return player_string.strip(), None, None


def parse_position(position_string):
    """
    Convert:
        RB1 -> ('RB', 1)
        WR23 -> ('WR', 23)
        K -> ('K', None)
        DST -> ('DST', None)
    """

    position_string = position_string.strip()

    position_match = re.match(r"[A-Z]+", position_string)
    rank_match = re.search(r"\d+", position_string)

    position = position_match.group() if position_match else None
    position_rank = int(rank_match.group()) if rank_match else None

    return position, position_rank


with open("datasets/adp.csv", "r") as file:
    reader = csv.DictReader(file)

    cleaned_players = []

    for row in reader:

        name, team, bye = parse_player(row["Player (Bye)"])

        position, position_rank = parse_position(row["POS"])

        cleaned_players.append({
            "rank": row["Rank"],
            "name": name,
            "position": position,
            "position_rank": position_rank,
            "team": team,
            "bye": bye,
            "sleeper_adp": row["Sleeper"],
            "consensus_adp": row["AVG"],
            "realtime_adp": row["Real-Time"]
        })


with open("datasets/adp_clean.csv", "w", newline="") as file:

    fieldnames = [
        "rank",
        "name",
        "position",
        "position_rank",
        "team",
        "bye",
        "sleeper_adp",
        "consensus_adp",
        "realtime_adp"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(cleaned_players)


print(f"Cleaned {len(cleaned_players)} players")
print("Saved to datasets/adp_clean.csv")

print("\nFirst 5 players:")

for player in cleaned_players[:5]:
    print(player)