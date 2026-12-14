# MFA coverage checker

This is a small Python script that reads a list of user accounts and picks out the ones that are a risk because they don't have multi-factor authentication (MFA), or haven't been used for a long time. It supports the MFA and admin privilege controls in the ASD Essential Eight.

## Why I built it

When doing Essential Eight uplift work, the MFA gaps are usually not across the whole organisation. It's normally a handful of accounts that got missed - an admin account, a contractor, or someone who left and whose account was never disabled. Going through an export by hand to find these takes time and it is easy to miss one.

I also wanted a practical project to build up my Python, so this was a good fit.

## What it does

The script:

-   reads the user accounts from `sample_users.csv`
-   skips disabled accounts, as they can't be used to sign in
-   lists the accounts without MFA
-   flags admin accounts without MFA as high risk
-   lists stale accounts (no sign-in for 90 days or more)
-   shows the number of accounts checked and the MFA coverage as a percentage

It does not connect to Microsoft 365 or change any accounts. It only reads the file.

## How to run

You need Python 3. Nothing else needs to be installed.

```
python3 my_mfa_check.py
```

The review date and the 90 day limit are set at the top of the script (`AS_OF` and `STALE_DAYS`) and can be changed there. I used a fixed date of 1 December 2026 so the results are the same each time it is run.

## Example output

```
STALE: Priya Patel - 150 days since last sign-in
Priya Patel
HIGH RISK (admin): Noah Taylor
STALE: Ava Lee - 200 days since last sign-in
STALE: Lucas Clark - 95 days since last sign-in
Lucas Clark
Grace Scott
STALE: Leo Green - 120 days since last sign-in

Accounts checked: 19
Without MFA: 4
MFA coverage: 79%
Stale accounts: 4
```

Some accounts show up twice because they have more than one problem. Those are the ones I would look at first.

## The data

All the users in `sample_users.csv` are made up and use the `example.com` domain. The `.gitignore` file stops any other CSV file being uploaded, so a real user export can't be published here by mistake.

## How I built it

I built this one step at a time with help from an AI assistant, writing, running and fixing each step myself and committing as I went. Along the way I edited the wrong column in the CSV while testing, left an extra `==` in a comparison that made the check quietly return nothing, and joined two lines of code into one by accident. Finding and fixing those taught me more than the parts that worked first time.

## Things to add next

-   save the results to a CSV file
-   handle a badly formatted date instead of stopping with an error
-   let the file name and date be entered when running the script
