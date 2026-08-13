import pandas as pd

players = pd.read_csv("../datasets/rankings.csv")

print(players.head())
print()
print(f"Loaded {len(players)} players.")