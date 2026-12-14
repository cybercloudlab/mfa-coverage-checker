import csv
from datetime import date

AS_OF = date(2026, 12, 1)
STALE_DAYS = 90
stale = 0
total = 0
no_mfa = 0

with open("sample_users.csv") as file:
    reader = csv.DictReader(file)
    for row in reader:
        if row["account_enabled"].strip().lower() != "yes":
            continue
        total = total + 1
        last_sign_in = date.fromisoformat(row["last_sign_in"].strip())
        days = (AS_OF - last_sign_in).days
        if days >= STALE_DAYS:
            stale = stale + 1
            print("STALE:", row["display_name"], "-", days, "days since last sign-in")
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
print("Stale accounts:", stale)