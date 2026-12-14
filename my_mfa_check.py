import csv

total = 0
no_mfa = 0

with open("sample_users.csv") as file:
    reader = csv.DictReader(file)
    for row in reader:
        if row["account_enabled"].strip().lower() != "yes":
            continue
        total = total + 1
        if row["mfa_registered"].strip().lower() == "no":
            no_mfa = no_mfa + 1
            if row["is_admin"].strip().lower() == "yes":
                print("HIGH RISK (admin):", row["display_name"])
            else:
                print(row["display_name"])

coverage = (total - no_mfa) / total * 100
print()
print("Accounts checked:", total)
print("Without MFA:", no_mfa)
print(f"MFA coverage: {coverage:.0f}%")