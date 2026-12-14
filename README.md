# MFA coverage checker

A small Python tool that reads a user account export and flags identity risks that the ASD Essential Eight targets:

- **Admin accounts without MFA** (highest risk: an attacker who gets one password gets admin rights)
- **Accounts without MFA**
- **Stale accounts**: enabled accounts nobody has signed in to for 90+ days, which are easy targets because no one notices misuse

It also reports overall MFA coverage as a percentage.

## Why

Multi-factor authentication and restricting administrative privileges are two of the Essential Eight mitigation strategies. In practice, the gaps are usually a few accounts that were missed: a service desk admin, a contractor, a leaver who was never disabled. This script finds them in seconds from a standard export.

## How to run

Requires Python 3.9 or later. No extra packages.

```
python mfa_checker.py sample_users.csv
```

Options:

| Option | What it does | Default |
| --- | --- | --- |
| `--stale-days 60` | Days without sign-in before an account counts as stale | 90 |
| `--as-of 2026-12-01` | Date to measure from (useful for repeatable results) | Today |

## Example output

```
MFA coverage report (as of 2026-12-01)
Enabled accounts checked: 19
MFA coverage: 79%

HIGH RISK - admin accounts without MFA: 1
  - Noah Taylor <noah.taylor@example.com> (admin, last sign-in 40 days ago)
...
```

## Input format

A CSV file with these columns:

| Column | Example |
| --- | --- |
| display_name | Alex Nguyen |
| user_principal_name | alex.nguyen@example.com |
| mfa_registered | Yes / No |
| is_admin | Yes / No |
| last_sign_in | 2026-11-28 (YYYY-MM-DD) |
| account_enabled | Yes / No |

## Security notes

- **Sample data only.** `sample_users.csv` is entirely made up and uses the reserved `example.com` domain. Never commit real user exports to a repository.
- **Input is validated.** Missing columns stop the script with a clear error. Rows with unexpected values are skipped with a warning rather than guessed at, because a wrong guess could hide a real risk.
- **Read-only.** The script only reads a file. It does not connect to Microsoft 365 or change any account.

## Possible next steps

- Export the report to CSV for a risk register
- Read sign-in data directly from Microsoft Graph instead of a CSV export
- Add unit tests
