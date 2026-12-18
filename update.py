"""Write data.json: GitHub contributions per day for the last year.

The GitHub Action in .github/workflows/update.yml runs this once a day.
It asks GitHub's GraphQL API for the contribution calendar of one user,
the same counts the public profile shows, and keeps only dates and numbers.

Usage: GITHUB_TOKEN=... python3 update.py [login]
"""

import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

LOGIN = sys.argv[1] if len(sys.argv) > 1 else "bushuyeu"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
"""
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch(login: str, token: str) -> dict:
    """Return the contribution calendar of a user from the GraphQL API."""
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise SystemExit(f"GraphQL errors: {payload['errors']}")
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN.")
    cal = fetch(LOGIN, token)
    all_days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    days = {
        d["date"]: [d["contributionCount"], LEVELS.get(d["contributionLevel"], 0)]
        for d in all_days
        if d["contributionCount"] > 0
    }
    data = {
        "user": LOGIN,
        "total": cal["totalContributions"],
        "start": all_days[0]["date"],
        "end": all_days[-1]["date"],
        "days": days,
    }
    old = None
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
        old.pop("updated", None)
    if old == data:
        print("No change.")
        return
    data["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"), sort_keys=True)
        f.write("\n")
    print(f"{data['total']} contributions, {len(days)} active days, {data['start']} to {data['end']}.")


if __name__ == "__main__":
    main()
