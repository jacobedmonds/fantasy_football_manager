import csv

with open("datasets/adp.csv", "r") as file:
    reader = csv.reader(file)

    rows = list(reader)

print("Number of rows:", len(rows))

print("\nColumns:")
print(rows[0])

print("\nFirst 5 players:")

for row in rows[1:6]:
    print(row)