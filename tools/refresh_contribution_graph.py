"""Generate a live contribution overview and weekly activity chart from GitHub GraphQL."""
from datetime import date, timedelta
from html import escape
from pathlib import Path
import os, json
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
USERNAME = os.environ.get("PROFILE_USERNAME", "Nitesh-Datascience")
TOKEN = os.environ.get("GITHUB_TOKEN")
OUT = ROOT / "assets"
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

def fetch_calendar():
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN is required; refusing to overwrite the existing graphs.")
    payload = json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode()
    req = Request("https://api.github.com/graphql", data=payload, headers={
        "Authorization": "Bearer " + TOKEN, "Content-Type": "application/json",
        "Accept": "application/vnd.github+json", "User-Agent": "CODLYTIC-Contribution-Graphs"})
    with urlopen(req, timeout=30) as response:
        data = json.load(response)
    user = data.get("data", {}).get("user")
    if data.get("errors") or not user:
        raise RuntimeError("GitHub GraphQL did not return a contribution calendar: " + str(data.get("errors", "user unavailable")))
    return user["contributionsCollection"]["contributionCalendar"]

def streaks(days):
    active = [date.fromisoformat(d["date"]) for d in days if d["contributionCount"] > 0]
    if not active:
        return 0, 0
    longest = current = run = 0
    previous = None
    for day in (date.fromisoformat(d["date"]) for d in days):
        count = next((x["contributionCount"] for x in days if x["date"] == day.isoformat()), 0)
        if count:
            run = run + 1 if previous == day - timedelta(days=1) else 1
            longest = max(longest, run)
            previous = day
        else:
            run = 0
            previous = None
    today = date.today()
    current = 0
    cursor = today if any(d["date"] == today.isoformat() and d["contributionCount"] for d in days) else today - timedelta(days=1)
    lookup = {date.fromisoformat(d["date"]): d["contributionCount"] for d in days}
    while lookup.get(cursor, 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    return current, longest

def overview_svg(calendar):
    weeks = calendar["weeks"][-52:]
    days = [d for w in weeks for d in w["contributionDays"]]
    total = calendar["totalContributions"]
    current, longest = streaks(days)
    max_count = max((d["contributionCount"] for d in days), default=0)
    colors = ["#17233b", "#263b56", "#75601f", "#c28b24", "#f5c451"]
    def level(n):
        if n == 0: return 0
        if n <= max(1, max_count * .25): return 1
        if n <= max(2, max_count * .5): return 2
        if n <= max(3, max_count * .75): return 3
        return 4
    p = ['<defs><linearGradient id="gold"><stop stop-color="#9b6a1c"/><stop offset=".55" stop-color="#f5c451"/><stop offset="1" stop-color="#ffe6a0"/></linearGradient></defs>',
         '<rect width="1120" height="360" rx="22" fill="#090f20"/><rect x="1" y="1" width="1118" height="358" rx="21" fill="none" stroke="#35415d"/>',
         '<path d="M20 2H1100" stroke="url(#gold)" stroke-width="3"/>',
         '<g font-family="Arial,sans-serif" fill="#f2f4fb">',
         '<text x="36" y="39" font-size="18" font-weight="700" letter-spacing="1.5">CONTRIBUTION OVERVIEW</text>']
    metrics = [(total, "TOTAL CONTRIBUTIONS"), (current, "CURRENT STREAK"), (longest, "LONGEST STREAK")]
    for i, (value, label) in enumerate(metrics):
        x = [188, 560, 932][i]
        p.append(f'<text x="{x}" y="100" text-anchor="middle" font-size="39" font-weight="700" fill="#f7d27a">{value:,}</text>')
        p.append(f'<text x="{x}" y="124" text-anchor="middle" font-size="12" letter-spacing="1.1" fill="#b7c1d5">{label}</text>')
        if i < 2: p.append(f'<path d="M{x+186} 65V137" stroke="#34415d"/>')
    p.append('<text x="36" y="174" font-size="15" font-weight="700" fill="#e9edf6">CONTRIBUTIONS IN THE LAST YEAR</text>')
    x0, y0, step, cell = 64, 203, 20, 13
    month_seen = set()
    for wi, week in enumerate(weeks):
        for day in week["contributionDays"]:
            d = date.fromisoformat(day["date"])
            if d.day <= 7 and d.month not in month_seen:
                p.append(f'<text x="{x0+wi*step}" y="194" font-size="10" fill="#8f9bb1">{d.strftime("%b")}</text>')
                month_seen.add(d.month)
            x, y, n = x0 + wi*step, y0 + d.weekday()*17, day["contributionCount"]
            p.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{colors[level(n)]}" stroke="#35415d" stroke-width=".4"><title>{n} contributions on {escape(d.isoformat())}</title></rect>')
    p.append('<text x="36" y="225" font-size="9" fill="#8290aa">Mon</text><text x="36" y="259" font-size="9" fill="#8290aa">Wed</text><text x="36" y="293" font-size="9" fill="#8290aa">Fri</text><text x="36" y="327" font-size="9" fill="#8290aa">Sun</text>')
    p.append('<text x="36" y="348" font-size="9" fill="#71809c">Live GitHub contribution calendar · refreshed daily</text>')
    p.append('</g>')
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="360" viewBox="0 0 1120 360" role="img" aria-labelledby="title desc"><title id="title">Live GitHub contribution overview for '+escape(USERNAME)+'</title><desc id="desc">'+str(total)+' contributions, current streak '+str(current)+' days, longest streak '+str(longest)+' days, with a daily heatmap for the last year.</desc>'+''.join(p)+'</svg>'

def activity_svg(calendar):
    weeks = calendar["weeks"][-52:]
    totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    maxv = max(totals, default=1) or 1
    p = ['<defs><linearGradient id="goldbar" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ffe08a"/><stop offset="1" stop-color="#c47d13"/></linearGradient></defs>',
         '<rect width="1120" height="300" rx="22" fill="#090f20"/><rect x="1" y="1" width="1118" height="298" rx="21" fill="none" stroke="#35415d"/>',
         '<path d="M20 2H1100" stroke="#e7b64c" stroke-width="3"/>',
         '<g font-family="Arial,sans-serif"><text x="34" y="42" fill="#f2f4fb" font-size="18" font-weight="700">CONTRIBUTION ACTIVITY</text>',
         '<text x="1084" y="42" text-anchor="end" fill="#aebbd1" font-size="12">Weekly contributions · last 52 weeks</text>',
         '<line x1="48" y1="242" x2="1080" y2="242" stroke="#53617b" stroke-opacity=".6"/>']
    x0, bw, gap, chart_h = 54, 12, 7, 158
    for i, (week, value) in enumerate(zip(weeks, totals)):
        h = max(2, chart_h * value / maxv)
        x, y = x0 + i*(bw+gap), 242-h
        p.append(f'<rect x="{x}" y="{y:.1f}" width="{bw}" height="{h:.1f}" rx="3" fill="url(#goldbar)"><title>{value} contributions in week starting {week["contributionDays"][0]["date"]}</title></rect>')
    for i in [0, 12, 24, 36, 48]:
        if i < len(weeks):
            label = date.fromisoformat(weeks[i]["contributionDays"][0]["date"]).strftime("%b")
            p.append(f'<text x="{x0+i*(bw+gap)}" y="264" fill="#8f9bb1" font-size="10">{label}</text>')
    p.append('<text x="34" y="286" fill="#71809c" font-size="9">Source: GitHub GraphQL contribution calendar · refreshed daily</text></g>')
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="300" viewBox="0 0 1120 300" role="img" aria-labelledby="title desc"><title id="title">Weekly GitHub contribution activity</title><desc id="desc">Weekly contribution counts for the last 52 weeks, rendered as gold bars.</desc>'+''.join(p)+'</svg>'

def main():
    calendar = fetch_calendar()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "contribution-overview.svg").write_text(overview_svg(calendar), encoding="utf-8")
    (OUT / "contribution-activity.svg").write_text(activity_svg(calendar), encoding="utf-8")
    print(f"Updated live contribution overview and weekly activity chart: {calendar['totalContributions']} contributions.")

if __name__ == "__main__":
    main()
