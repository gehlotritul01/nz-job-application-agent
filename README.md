# NZ job application agent

Filters job ads against NZ student visa limits, ranks them by your skills,
tracks them in a CSV file and drafts cover letters and emails for you to review.

## Run

    pip install -r requirements.txt
    cp profile.example.json profile.json
    cp jobs.example.json jobs.json
    python agent.py jobs.json profile.json
    python agent.py jobs.json profile.json --cv cv.txt --letters   # needs ANTHROPIC_API_KEY

## Daily use

    python agent.py jobs.json profile.json          # ranked list, skips jobs already applied to
    python agent.py --applied https://example.com/job/1

`daily_limit` is a ceiling shown next to today's count. It is not a target: ineligible
jobs are never promoted to fill it. Ads asking for more experience than you have, or
for on-site work outside your `cities`, are marked `check`.

## What it does not do

- It does not scrape or auto-apply on SEEK or LinkedIn. Check their terms; add ads to `jobs.json` yourself.
- It does not send email. `gmail_drafts.create_draft` only saves drafts.
- The rules in `filters.py` are simple text checks. Read each ad before applying.

Never commit your CV, `profile.json`, `jobs.json`, `applications.csv`, letters or credentials.
