"""
MFA coverage checker

Reads a CSV export of user accounts and reports three identity risks
linked to the ASD Essential Eight (multi-factor authentication and
restricting administrative privileges):

  1. Enabled accounts without MFA
  2. Admin accounts without MFA (highest risk)
  3. Stale accounts: enabled but not signed in for N days

Uses only Python's standard library, so there is nothing to install.

Usage:
    python mfa_checker.py sample_users.csv
    python mfa_checker.py sample_users.csv --stale-days 60 --as-of 2026-12-01
"""

import argparse
import csv
import sys
from datetime import date

# The columns the input file must have. Checking for them up front means
# a wrong or malformed file is rejected with a clear message instead of
# crashing halfway through.
REQUIRED_COLUMNS = {
    "display_name",
    "user_principal_name",
    "mfa_registered",
    "is_admin",
    "last_sign_in",
    "account_enabled",
}


def to_bool(value):
    """Turn 'Yes'/'No' (or 'True'/'False') text into True/False.

    Anything unexpected raises an error rather than being guessed at,
    because a wrong guess could hide a real risk.
    """
    text = value.strip().lower()
    if text in ("yes", "true", "y", "1"):
        return True
    if text in ("no", "false", "n", "0"):
        return False
    raise ValueError(f"expected Yes or No, got {value!r}")


def load_users(path):
    """Read the CSV file and return a list of cleaned-up user records."""
    try:
        with open(path, newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)

            missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
            if missing:
                sys.exit(f"Error: missing column(s): {', '.join(sorted(missing))}")

            users = []
            # Row 1 is the header, so data starts at row 2.
            for row_number, row in enumerate(reader, start=2):
                try:
                    users.append({
                        "name": row["display_name"].strip(),
                        "upn": row["user_principal_name"].strip(),
                        "mfa": to_bool(row["mfa_registered"]),
                        "admin": to_bool(row["is_admin"]),
                        "enabled": to_bool(row["account_enabled"]),
                        "last_sign_in": date.fromisoformat(row["last_sign_in"].strip()),
                    })
                except ValueError as error:
                    # Skip the bad row but say so: silently dropping
                    # data could hide an account that needed attention.
                    print(f"Warning: skipped row {row_number}: {error}", file=sys.stderr)
            return users
    except FileNotFoundError:
        sys.exit(f"Error: file not found: {path}")


def find_risks(users, as_of, stale_days):
    """Sort enabled accounts into the three risk groups."""
    active = [u for u in users if u["enabled"]]  # disabled accounts can't sign in
    no_mfa = [u for u in active if not u["mfa"]]
    admin_no_mfa = [u for u in no_mfa if u["admin"]]
    stale = [u for u in active if (as_of - u["last_sign_in"]).days >= stale_days]
    return active, no_mfa, admin_no_mfa, stale


def print_section(title, users, as_of):
    print(f"\n{title}: {len(users)}")
    for u in users:
        days = (as_of - u["last_sign_in"]).days
        role = "admin" if u["admin"] else "user"
        print(f"  - {u['name']} <{u['upn']}> ({role}, last sign-in {days} days ago)")


def main():
    parser = argparse.ArgumentParser(description="Report MFA gaps and stale accounts.")
    parser.add_argument("csv_file", help="path to the user export CSV")
    parser.add_argument("--stale-days", type=int, default=90,
                        help="days without sign-in before an account counts as stale (default 90)")
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today(),
                        help="date to measure from, YYYY-MM-DD (default today)")
    args = parser.parse_args()

    if args.stale_days < 1:
        sys.exit("Error: --stale-days must be 1 or more")

    users = load_users(args.csv_file)
    active, no_mfa, admin_no_mfa, stale = find_risks(users, args.as_of, args.stale_days)

    coverage = 100 * (len(active) - len(no_mfa)) / len(active) if active else 0

    print(f"MFA coverage report (as of {args.as_of})")
    print(f"Enabled accounts checked: {len(active)}")
    print(f"MFA coverage: {coverage:.0f}%")
    print_section("HIGH RISK - admin accounts without MFA", admin_no_mfa, args.as_of)
    print_section("Accounts without MFA", no_mfa, args.as_of)
    print_section(f"Stale accounts (no sign-in for {args.stale_days}+ days)", stale, args.as_of)


if __name__ == "__main__":
    main()
