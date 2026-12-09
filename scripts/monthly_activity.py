#!/usr/bin/env python3
"""Generate a monthly contribution card using GitHub's contribution calendar."""
import calendar
import datetime as dt
import json
import os
from pathlib import Path
import urllib.request

now = dt.datetime.now(dt.timezone.utc)
start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
query = """query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}"""
body = json.dumps({"query": query, "variables": {"login": "7omm1", "from": start.isoformat(), "to": now.isoformat()}}).encode()
request = urllib.request.Request("https://api.github.com/graphql", data=body, headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json", "User-Agent": "7omm1-profile"})
with urllib.request.urlopen(request, timeout=30) as response:
    data = json.load(response)
if data.get("errors") or not data.get("data", {}).get("user"):
    raise RuntimeError(f"GitHub API error: {data.get('errors', 'user not found')}")
weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
counts = {day["date"]: day["contributionCount"] for week in weeks for day in week["contributionDays"]}
months = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
total = sum(counts.values())
colors = ["#29283d", "#5b4a9b", "#8063cf", "#ad83f4", "#d8c2ff"]
rects = []
for day in range(1, calendar.monthrange(now.year, now.month)[1] + 1):
    date = dt.date(now.year, now.month, day)
    count = counts.get(date.isoformat(), 0)
    color = colors[0 if count == 0 else 1 if count == 1 else 2 if count <= 3 else 3 if count <= 6 else 4]
    x = 28 + ((day - 1) % 16) * 31
    y = 112 + ((day - 1) // 16) * 36
    rects.append(f'<rect x="{x}" y="{y}" width="23" height="23" rx="5" fill="{color}"><title>{date.isoformat()}: {count} contribuciones</title></rect>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="550" height="213" viewBox="0 0 550 213" role="img" aria-label="{total} contribuciones en {months[now.month - 1]} de {now.year}">
<rect width="550" height="213" rx="16" fill="#181825"/>
<text x="28" y="43" fill="#c5a8ff" font-family="sans-serif" font-size="13" font-weight="bold" letter-spacing="2">ACTIVIDAD MENSUAL</text>
<text x="28" y="80" fill="#f5f3ff" font-family="sans-serif" font-size="25" font-weight="bold">{total} contribuciones</text>
<text x="522" y="80" text-anchor="end" fill="#aaa7bf" font-family="sans-serif" font-size="14">{months[now.month - 1]} {now.year}</text>
{''.join(rects)}
<text x="28" y="198" fill="#aaa7bf" font-family="sans-serif" font-size="11">Cada cuadro representa un día · UTC</text>
</svg>'''
Path("assets/monthly-activity.svg").write_text(svg + "\n", encoding="utf-8")
