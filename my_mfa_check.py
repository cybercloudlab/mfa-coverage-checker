import csv
with open ("sample_users.csv") as file:
    reader = csv.DictReader (file)
    for row in reader:
        if row["mfa_registered"] == "No":
          print(row["display_name"])
          