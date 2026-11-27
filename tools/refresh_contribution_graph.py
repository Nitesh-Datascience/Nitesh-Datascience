"""Generate a self-hosted GitHub contribution heatmap SVG using the GraphQL API."""
from datetime import date
from html import escape
from pathlib import Path
import json
import os
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "contribution-activity.svg"
USERNAME = os.environ.get("PROFILE_USERNAME", "Nitesh-Datascience")
TOKEN = os.environ.get("GITHUB_TOKEN")
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date contributionCount }
        }
      }
    }
  }
}
"""

def fetch_calendar():
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN is required; refusing to overwrite the existing graph.")
    payload = json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode()
    req = Request("https://api.github.com/graphql", data=payload, headers={
        "Authorization": "Bearer " + TOKEN,
        "Content-Type": "application/json",
        "Accept": "application/vnd.github+json",
        "User-Agent": "CODLYTIC-Contribution-Graph"
    })
    with urlopen(req, timeout=30) as response:
        data = json.load(response)
    if data.get("errors") or not data.get("data", {}).get("user"):
        raise RuntimeError("GitHub GraphQL did not return a contribution calendar: " + str(data.get("errors", "user unavailable")))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]

def render(calendar):
    weeks = calendar["weeks"][-52:]
    days = [day for week in weeks for day in week["contributionDays"]]
    counts = [d["contributionCount"] for d in days]
    maximum = max(counts, default=0)
    thresholds = [0, 1, max(2, round(maximum * .25)), max(3, round(maximum * .5)), max(4, round(maximum * .75))]
    colors = ["#17233b", "#174b63", "#087f9c", "#16b6c8", "#63e6be"]
    def level(n):
        if n <= 0: return 0
        if n < thresholds[2]: return 1
        if n < thresholds[3]: return 2
        if n < thresholds[4]: return 3
        return 4

    width, height = 1120, 194
    parts = [
      '<defs><linearGradient id="edge"><stop stop-color="#8B5CF6"/><stop offset=".52" stop-color="#22D3EE"/><stop offset="1" stop-color="#34D399"/></linearGradient></defs>',
      '<rect width="1120" height="194" rx="18" fill="#080f20"/>',
      '<rect x="1" y="1" width="1118" height="192" rx="17" fill="none" stroke="#25395f"/>',
      '<path d="M18 2H1102" stroke="url(#edge)" stroke-width="3"/>',
      '<g font-family="Arial, sans-serif">',
      '<text x="26" y="32" fill="#eaf2ff" font-size="17" font-weight="700">CONTRIBUTION ACTIVITY</text>',
      f'<text x="1090" y="32" fill="#7ddff2" font-size="13" text-anchor="end">{calendar["totalContributions"]:,} contributions in the last year</text>',
      '<text x="26" y="54" fill="#91a4c6" font-size="10">LESS</text>'
    ]
    x0, y0, step, cell = 54, 68, 20, 14
    month_seen = set()
    for wi, week in enumerate(weeks):
        if not week["contributionDays"]:
            continue
        first = date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month not in month_seen:
            parts.append(f'<text x="{x0 + wi*step}" y="57" fill="#91a4c6" font-size="10">{first.strftime("%b")}</text>')
            month_seen.add(first.month)
        for day in week["contributionDays"]:
            d = date.fromisoformat(day["date"])
            y = y0 + d.weekday() * 16
            x = x0 + wi * step
            n = day["contributionCount"]
            title = escape(f"{n} contributions on {d.isoformat()}")
            parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{colors[level(n)]}" stroke="#29415f" stroke-width=".35"><title>{title}</title></rect>')
    parts += [
      '<text x="26" y="83" fill="#91a4c6" font-size="10">Mon</text>',
      '<text x="26" y="115" fill="#91a4c6" font-size="10">Wed</text>',
      '<text x="26" y="147" fill="#91a4c6" font-size="10">Fri</text>',
      '<text x="26" y="179" fill="#91a4c6" font-size="10">Sun</text>',
      '<text x="26" y="188" fill="#64799e" font-size="9">Source: GitHub contributions · refreshed daily</text>',
      '<text x="938" y="183" fill="#91a4c6" font-size="10">MORE</text>'
    ]
    for i, color in enumerate(colors):
        parts.append(f'<rect x="{974 + i*21}" y="171" width="14" height="12" rx="3" fill="{color}"/>')
    parts.append('</g>')
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="194" viewBox="0 0 1120 194" role="img" aria-labelledby="title desc"><title id="title">GitHub contribution activity for ' + escape(USERNAME) + '</title><desc id="desc">A daily heatmap of GitHub contributions over the last year, with contribution totals from GitHub GraphQL.</desc>' + ''.join(parts) + '</svg>'

def main():
    calendar = fetch_calendar()
    svg = render(calendar)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(svg, encoding="utf-8")
    print(f"Updated contribution heatmap: {calendar['totalContributions']} contributions.")

if __name__ == "__main__":
    main()
