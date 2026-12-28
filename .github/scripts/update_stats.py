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

longest_streak = 0
cur = 0
for _, count in days:
    if count > 0:
        cur += 1
        if cur > longest_streak:
            longest_streak = cur
    else:
        cur = 0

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

updated_at = datetime.now(timezone.utc).strftime("%Y.%m.%d // %H:%M UTC")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 200" width="540" height="200" role="img" aria-label="Sci-Fi Live GitHub Telemetry">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050814" />
      <stop offset="55%" stop-color="#0a1124" />
      <stop offset="100%" stop-color="#110b29" />
    </linearGradient>
    <linearGradient id="ring" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00f0ff" />
      <stop offset="100%" stop-color="#8b5cf6" />
    </linearGradient>
    <linearGradient id="borderGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00f0ff" stop-opacity="0.85" />
      <stop offset="50%" stop-color="#8b5cf6" stop-opacity="0.55" />
      <stop offset="100%" stop-color="#00f0ff" stop-opacity="0.85" />
    </linearGradient>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#00f0ff" stroke-opacity="0.06" stroke-width="1" />
    </pattern>
  </defs>
  <style>
    .hud-title {{ font-family: 'Consolas', 'Courier New', monospace; font-weight: 700; font-size: 12.5px; fill: #00f0ff; letter-spacing: 1.5px; }}
    .num {{ font-family: 'Consolas', 'Courier New', monospace; font-weight: 800; font-size: 32px; fill: #f0f9ff; }}
    .num-accent {{ font-family: 'Consolas', 'Courier New', monospace; font-weight: 800; font-size: 32px; fill: #00f0ff; }}
    .lbl {{ font-family: 'Consolas', 'Courier New', monospace; font-weight: 700; font-size: 10.5px; fill: #a5b4fc; letter-spacing: 1.2px; }}
    .sub {{ font-family: 'Consolas', 'Courier New', monospace; font-size: 10px; fill: #64748b; letter-spacing: 0.6px; }}
    @keyframes spinArc {{
      0% {{ transform: rotate(0deg); }}
      100% {{ transform: rotate(360deg); }}
    }}
    @keyframes blinkDot {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.25; }}
    }}
    .arc {{ transform-origin: 270px 98px; animation: spinArc 12s linear infinite; }}
    .live-dot {{ animation: blinkDot 1.6s ease-in-out infinite; }}
  </style>

  <!-- Chamfered Sci-Fi Frame -->
  <polygon points="18,2 522,2 538,18 538,182 522,198 18,198 2,182 2,18" fill="url(#bg)" stroke="url(#borderGrad)" stroke-width="1.5" />
  <polygon points="18,2 522,2 538,18 538,182 522,198 18,198 2,182 2,18" fill="url(#grid)" />

  <!-- Corner Brackets -->
  <g stroke="#00f0ff" stroke-width="2" fill="none">
    <path d="M 8 28 L 8 18 L 18 8 L 28 8" />
    <path d="M 512 8 L 522 8 L 532 18 L 532 28" />
    <path d="M 8 172 L 8 182 L 18 192 L 28 192" />
    <path d="M 512 192 L 522 192 L 532 182 L 532 172" />
  </g>

  <!-- Header Bar -->
  <circle cx="24" cy="28" r="3.5" fill="#00f0ff" class="live-dot" />
  <text x="35" y="32" class="hud-title">SYS // LIVE TELEMETRY</text>
  <text x="516" y="32" text-anchor="end" class="sub">SYNC {updated_at}</text>
  <line x1="18" y1="42" x2="522" y2="42" stroke="#00f0ff" stroke-opacity="0.3" stroke-width="1" />

  <!-- Col 1: Total Contributions -->
  <text x="95" y="102" text-anchor="middle" class="num-accent">{total_contributions}</text>
  <text x="95" y="128" text-anchor="middle" class="lbl">CONTRIBUTIONS</text>
  <text x="95" y="146" text-anchor="middle" class="sub">[ 365D WINDOW ]</text>

  <line x1="185" y1="62" x2="185" y2="168" stroke="#00f0ff" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="3 3" />

  <!-- Col 2: Current Streak -->
  <circle cx="270" cy="98" r="35" fill="none" stroke="#1e293b" stroke-width="4" />
  <circle cx="270" cy="98" r="35" fill="none" stroke="url(#ring)" stroke-width="4" stroke-dasharray="145 75" stroke-linecap="round" class="arc" />
  <text x="270" y="109" text-anchor="middle" class="num">{current_streak}</text>
  <text x="270" y="152" text-anchor="middle" class="lbl" fill="#00f0ff">STREAK // DAYS</text>
  <text x="270" y="168" text-anchor="middle" class="sub">ACTIVE NODE</text>

  <line x1="355" y1="62" x2="355" y2="168" stroke="#00f0ff" stroke-opacity="0.22" stroke-width="1" stroke-dasharray="3 3" />

  <!-- Col 3: Longest Streak & Public Repos -->
  <text x="445" y="102" text-anchor="middle" class="num">{longest_streak}</text>
  <text x="445" y="128" text-anchor="middle" class="lbl">MAX STREAK</text>
  <text x="445" y="146" text-anchor="middle" class="sub">[ {public_repos} PUBLIC REPOS ]</text>

  <!-- Bottom HUD Tick Bar -->
  <line x1="18" y1="180" x2="522" y2="180" stroke="#8b5cf6" stroke-opacity="0.35" stroke-width="1" />
  <text x="270" y="191" text-anchor="middle" class="sub">NODE: {USERNAME} // STATUS: ONLINE</text>
</svg>
'''

os.makedirs("assets", exist_ok=True)
with open("assets/live-stats.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print(f"Generated sci-fi assets/live-stats.svg: total={total_contributions}, current={current_streak}, longest={longest_streak}, repos={public_repos}")