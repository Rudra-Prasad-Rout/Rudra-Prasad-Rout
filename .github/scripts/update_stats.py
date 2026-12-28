import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "Rudra-Prasad-Rout")
TOKEN = os.environ["GITHUB_TOKEN"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
    repositories(privacy: PUBLIC) {
      totalCount
    }
  }
}
"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "profile-live-stats",
    },
)

with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode("utf-8"))

user = data["data"]["user"]
cal = user["contributionsCollection"]["contributionCalendar"]
total_contributions = cal["totalContributions"]
public_repos = user["repositories"]["totalCount"]

days = []
for week in cal["weeks"]:
    for d in week["contributionDays"]:
        days.append((d["date"], d["contributionCount"]))

days.sort(key=lambda x: x[0])

# Longest streak
longest_streak = 0
cur = 0
for _, count in days:
    if count > 0:
        cur += 1
        if cur > longest_streak:
            longest_streak = cur
    else:
        cur = 0

# Current streak (walk backwards from today; allow today to be 0 if yesterday > 0)
today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
current_streak = 0
idx = len(days) - 1
while idx >= 0 and days[idx][0] > today_str:
    idx -= 1
if idx >= 0 and days[idx][0] == today_str and days[idx][1] == 0:
    idx -= 1
while idx >= 0 and days[idx][1] > 0:
    current_streak += 1
    idx -= 1

updated_at = datetime.now(timezone.utc).strftime("%b %d, %Y %H:%M UTC")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 200" width="540" height="200" role="img" aria-label="Live GitHub Contributions">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1117" />
      <stop offset="100%" stop-color="#111827" />
    </linearGradient>
    <linearGradient id="ring" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8" />
      <stop offset="100%" stop-color="#818cf8" />
    </linearGradient>
  </defs>
  <style>
    .title {{ font-family: 'Segoe UI', system-ui, sans-serif; font-weight: 700; font-size: 14px; fill: #38bdf8; }}
    .num {{ font-family: 'Segoe UI', system-ui, sans-serif; font-weight: 800; font-size: 32px; fill: #f8fafc; }}
    .num-accent {{ font-family: 'Segoe UI', system-ui, sans-serif; font-weight: 800; font-size: 32px; fill: #38bdf8; }}
    .lbl {{ font-family: 'Segoe UI', system-ui, sans-serif; font-weight: 600; font-size: 13px; fill: #cbd5e1; }}
    .sub {{ font-family: 'Consolas', 'Courier New', monospace; font-size: 11px; fill: #64748b; }}
  </style>

  <rect x="2" y="2" width="536" height="196" rx="14" fill="url(#bg)" stroke="#1e293b" stroke-width="1.5" />
  <text x="24" y="30" class="title">⚡ Live GitHub Activity</text>
  <text x="516" y="30" text-anchor="end" class="sub">Updated {updated_at}</text>
  <line x1="20" y1="42" x2="520" y2="42" stroke="#1e293b" stroke-width="1" />

  <!-- Col 1: Total Contributions -->
  <text x="95" y="102" text-anchor="middle" class="num-accent">{total_contributions}</text>
  <text x="95" y="130" text-anchor="middle" class="lbl">Total Contributions</text>
  <text x="95" y="150" text-anchor="middle" class="sub">Last 12 months</text>

  <line x1="185" y1="62" x2="185" y2="165" stroke="#1e293b" stroke-width="1.5" />

  <!-- Col 2: Current Streak -->
  <circle cx="270" cy="96" r="34" fill="none" stroke="#1e293b" stroke-width="5" />
  <circle cx="270" cy="96" r="34" fill="none" stroke="url(#ring)" stroke-width="5" stroke-dasharray="170 44" stroke-linecap="round" />
  <text x="270" y="107" text-anchor="middle" class="num">{current_streak}</text>
  <text x="270" y="148" text-anchor="middle" class="lbl" fill="#38bdf8">Current Streak</text>
  <text x="270" y="166" text-anchor="middle" class="sub">Days</text>

  <line x1="355" y1="62" x2="355" y2="165" stroke="#1e293b" stroke-width="1.5" />

  <!-- Col 3: Longest Streak & Public Repos -->
  <text x="445" y="102" text-anchor="middle" class="num">{longest_streak}</text>
  <text x="445" y="130" text-anchor="middle" class="lbl">Longest Streak</text>
  <text x="445" y="150" text-anchor="middle" class="sub">{public_repos} Public Repos</text>
</svg>
'''

os.makedirs("assets", exist_ok=True)
with open("assets/live-stats.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print(f"Generated assets/live-stats.svg: total={total_contributions}, current={current_streak}, longest={longest_streak}, repos={public_repos}")