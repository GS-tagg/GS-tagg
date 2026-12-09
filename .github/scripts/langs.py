import json, math, os, urllib.request
//this is all llm slop
TOKEN = os.environ["TOKEN"]

def get(url):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

repos, page = [], 1
while True:
    batch = get(f"https://api.github.com/user/repos?affiliation=owner&per_page=100&page={page}")
    if not batch:
        break
    repos += batch
    page += 1

totals = {}
for r in repos:
    if r["fork"]:
        continue
    for lang, n in get(r["languages_url"]).items():
        totals[lang] = totals.get(lang, 0) + n

items = sorted(totals.items(), key=lambda x: -x[1])
top = items[:8]
other = sum(n for _, n in items[8:])
if other:
    top.append(("Other", other))
total = sum(n for _, n in top)

COLORS = {"Rust": "#dea584", "C": "#a8b9cc", "Python": "#3572A5",
          "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "C++": "#f34b7d",
          "Java": "#b07219", "HTML": "#e34c26", "CSS": "#8957e5",
          "Shell": "#89e051", "Lua": "#5a5aff", "Other": "#8b949e"}
FALLBACK = ["#e6a23c", "#2ea043", "#d2a8ff", "#ff7b72", "#79c0ff", "#ffa657"]

R = 60
C = 2 * math.pi * R
offset = 0
circles, legend = [], []
for i, (lang, n) in enumerate(top):
    color = COLORS.get(lang, FALLBACK[i % len(FALLBACK)])
    length = n / total * C
    circles.append(
        f'<circle cx="80" cy="80" r="{R}" fill="none" stroke="{color}" '
        f'stroke-width="28" stroke-dasharray="{length:.2f} {C - length:.2f}" '
        f'stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 80 80)"/>')
    offset += length
    y = 28 + i * 22
    legend.append(
        f'<circle cx="190" cy="{y - 5}" r="6" fill="{color}"/>'
        f'<text x="204" y="{y}" fill="#8b949e" font-size="14" '
        f'font-family="Segoe UI, Helvetica, Arial, sans-serif">'
        f'{lang} {n / total * 100:.1f}%</text>')

height = max(160, 28 + len(top) * 22)
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="{height}" '
       f'viewBox="0 0 360 {height}">' + "".join(circles) + "".join(legend) + "</svg>")
open("langs.svg", "w").write(svg)
