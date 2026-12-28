import json
import subprocess
from pathlib import Path

query = """{user(login:"mathilde-barraque"){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{weekday contributionCount date}}}}}}"""
response = subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + query])
calendar = json.loads(response)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
days = [d for week in weeks for d in week["contributionDays"]]
colors = ["#302037", "#79557f", "#ad78b4", "#eb9bd2", "#ffd1e7"]
base = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="226" viewBox="0 0 960 226">',
        '<rect width="960" height="226" rx="14" fill="#100c19"/>',
        '<g transform="translate(46 32)" fill="#ffb6d9" stroke="#dc83b4" stroke-width="1.5">'
        '<path d="M0 0Q-19 -19 -18 -3Q-20 13 -2 4L-8 16L0 12L4 17L5 4Q22 14 19 -3Q20 -18 2 -1Z"/>'
        '<circle r="4" fill="#ffe5f2"/></g>',
        '<g font-family="system-ui,sans-serif" fill="#ffdaef">',
        f'<text x="80" y="39" font-size="21">{calendar["totalContributions"]:,} contributions in the last year</text>',
        f'<text x="928" y="38" text-anchor="end" font-size="15">{sum(d["contributionCount"] > 0 for d in days)} active days</text>',
        f'<text x="32" y="204" font-size="13" fill="#c6aecf">{days[0]["date"]}  /  {days[-1]["date"]}</text></g>']
route = []
for i, week in enumerate(weeks):
    column = []
    for day in week["contributionDays"]:
        x, y = 33 + i * 17, 61 + day["weekday"] * 17
        level = min(4, day["contributionCount"].bit_length())
        base.append(f'<rect x="{x}" y="{y}" width="13" height="13" rx="5" fill="{colors[level]}"/>')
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

# Project the calendar onto an oblique plane and extrude one tower per day.
terrain = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 360" width="960" height="360">',
           '<rect width="960" height="360" rx="14" fill="#100b19"/>',
           '<g font-family="monospace" fill="#f8e9ff"><text x="34" y="39" font-size="20">CONTRIBUTION TERRAIN</text>',
           '<text x="34" y="62" font-size="13" fill="#c19ad1">Past year / daily elevation</text></g>']
for week_index, week in enumerate(weeks):
    for day in week["contributionDays"]:
        row = day["weekday"]
        x = 70 + week_index * 15 - row * 5
        y = 136 + week_index * 1.15 + row * 8
        count = day["contributionCount"]
        height = 2 + min(64, count.bit_length() * 8)
        shade = colors[min(4, count.bit_length())]
        terrain.append(f'<g><title>{day["date"]}: {count}</title>'
                       f'<path d="M{x} {y-height}l14 1 -4 7 -14 -1z" fill="{shade}" stroke="#63406e" stroke-width=".5"/>'
                       f'<path d="M{x-4} {y-height+7}l14 1v{height}l-14 -1z" fill="#4a245c"/>'
                       f'<path d="M{x+10} {y-height+8}l4 -7v{height}l-4 7z" fill="#291534"/>')
        if count:
            terrain.append(f'<animate attributeName="opacity" values="1;.62;1" dur="4s" begin="-{week_index%4}s" repeatCount="indefinite"/>')
        terrain.append('</g>')
streak = longest = 0
for day in days:
    streak = streak + 1 if day["contributionCount"] else 0
    longest = max(longest, streak)
records = [("PEAK DAY", max(d["contributionCount"] for d in days), "contributions"),
           ("BEST WEEK", max(sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks), "contributions"),
           ("LONGEST STREAK", longest, "days")]
for i, (label, value, unit) in enumerate(records):
    x = 34 + i * 307
    terrain.append(f'<g transform="translate({x} 286)" font-family="monospace">'
                   '<path d="M1 0h22l-3 13-6 4v5h5v3H5v-3h5v-5l-6-4z" fill="#fc89c6"/>'
                   f'<text x="34" y="14" fill="#d9a1f7" font-size="14">{label}</text>'
                   f'<text x="34" y="40" fill="#fff1fd" font-size="19">{value} {unit}</text></g>')
Path("assets/terrain.svg").write_text("".join(terrain) + "</svg>\n", encoding="utf-8")
