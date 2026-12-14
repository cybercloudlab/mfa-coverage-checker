import csv
with open ("sample_users.csv") as file:
    reader = csv.DictReader (file)
    for row in reader:
        if row["mfa_registered"].strip().lower() =="no":
          print(row["display_name"])
