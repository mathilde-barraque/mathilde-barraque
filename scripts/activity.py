import json
import subprocess
from pathlib import Path

query = """{user(login:"mathilde-barraque"){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{weekday contributionCount date}}}}}}"""
response = subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + query])
calendar = json.loads(response)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
days = [d for week in weeks for d in week["contributionDays"]]
colors = ["#231831", "#543078", "#8241b2", "#b75cd6", "#fc85c6"]
base = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="226" viewBox="0 0 960 226">',
        '<rect width="960" height="226" rx="14" fill="#100c19"/>',
        '<g font-family="monospace" fill="#f3e7ff">',
        f'<text x="32" y="39" font-size="21">{calendar["totalContributions"]:,} contributions</text>',
        f'<text x="928" y="38" text-anchor="end" font-size="15">{sum(d["contributionCount"] > 0 for d in days)} active days</text>',
        f'<text x="32" y="204" font-size="13" fill="#c6aecf">{days[0]["date"]}  /  {days[-1]["date"]}</text></g>']
route = []
for i, week in enumerate(weeks):
    column = []
    for day in week["contributionDays"]:
        x, y = 33 + i * 17, 61 + day["weekday"] * 17
        level = min(4, day["contributionCount"].bit_length())
        base.append(f'<rect x="{x}" y="{y}" width="13" height="13" rx="3" fill="{colors[level]}"/>')
        column.append((x + 6.5, y + 6.5))
    route.extend(reversed(column) if i % 2 else column)
for arcade in (False, True):
    points = route if arcade else sorted(route, key=lambda p: (p[1], p[0] if int((p[1]-67.5)/17)%2 == 0 else -p[0]))
    path = "M" + " L".join(f"{x} {y}" for x, y in points)
    art = base.copy()
    shapes = ['<path d="M0 -8 8 0 0 8 -8 0Z" fill="#ff86ca"/><circle r="3" fill="#321746"/>'] if arcade else [f'<circle r="{r}" fill="{c}"/>' for r,c in [(4,"#9d53dc"),(5,"#cd6bd7"),(6,"#ff9ad5")]]
    for i, shape in enumerate(shapes):
        art.append(f'<g>{shape}<animateMotion path="{path}" dur="60s" begin="-{i*.16+1}s" repeatCount="indefinite"/></g>')
    filename = "arcade" if arcade else "activity"
    Path(f"assets/{filename}.svg").write_text("".join(art) + "</svg>\n", encoding="utf-8")
