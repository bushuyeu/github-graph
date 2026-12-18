# github-graph

My GitHub contributions per day for the last year. The [projects page](https://bushuyeu.com/projects) draws its calendar from `data.json`, served at `https://bushuyeu.com/github-graph/data.json`.

A GitHub Action (`.github/workflows/update.yml`) runs `update.py` once a day, at 00:05 in Honolulu, and commits `data.json` when it changed. Do not edit it by hand. To run it now: Actions → update → Run workflow.

`update.py` asks GitHub's GraphQL API for the contribution calendar, the same counts the public profile shows. Private work appears only as a count, as it does on the profile.

| Field | What it holds |
| --- | --- |
| `user` | GitHub login |
| `total` | Contributions from `start` to `end` |
| `start`, `end` | First and last day of the calendar |
| `days` | Day, then two numbers: contributions, and GitHub's color level (1 to 4). Days with no contributions are left out |
| `updated` | When the data last changed (UTC) |
