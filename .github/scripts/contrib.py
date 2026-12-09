"""Render a minimal 2D GitHub contribution graph as SVG (stdlib only)."""
import json, os, sys, urllib.request
from datetime import date

Q = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount contributionLevel date weekday}}}}}}"""
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
CELL, GAP, TOP = 10, 3, 34
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": Q, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        sys.exit(data["errors"])
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def render(cal):
    weeks = cal["weeks"]
    w = len(weeks) * (CELL + GAP) - GAP
    h = TOP + 7 * (CELL + GAP) - GAP
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           "<style>text{font:11px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#57606a}"
           ".t{font-size:13px;font-weight:600;fill:#24292f}"
           ".l0{fill:#ebedf0}.l1{fill:#9be9a8}.l2{fill:#40c463}.l3{fill:#30a14e}.l4{fill:#216e39}"
           "@media(prefers-color-scheme:dark){text{fill:#8b949e}.t{fill:#e6edf3}"
           ".l0{fill:#161b22}.l1{fill:#0e4429}.l2{fill:#006d32}.l3{fill:#26a641}.l4{fill:#39d353}}</style>",
           f'<text class="t" x="0" y="13">{cal["totalContributions"]:,} contributions in the last year</text>']
    last_month = None
    for x, week in enumerate(weeks):
        m = date.fromisoformat(week["contributionDays"][0]["date"]).month
        if m != last_month and x < len(weeks) - 2:
            out.append(f'<text x="{x * (CELL + GAP)}" y="{TOP - 6}">{MONTHS[m - 1]}</text>')
            last_month = m
        for d in week["contributionDays"]:
            out.append(f'<rect class="l{LEVEL[d["contributionLevel"]]}" x="{x * (CELL + GAP)}" '
                       f'y="{TOP + d["weekday"] * (CELL + GAP)}" width="{CELL}" height="{CELL}" rx="2">'
                       f'<title>{d["contributionCount"]} on {d["date"]}</title></rect>')
    return "\n".join(out + ["</svg>"])


if __name__ == "__main__":
    cal = fetch(os.environ["USERNAME"], os.environ["GITHUB_TOKEN"])
    os.makedirs("contrib", exist_ok=True)
    open("contrib/contributions.svg", "w").write(render(cal))
