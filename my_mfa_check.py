import csv
with open ("sample_users.csv") as file:
    reader = csv.DictReader (file)
    for row in reader:
        print(row["display_name"])
        