"""Builds card.svg, the terminal-style card shown on my GitHub profile.

Edit INFO below to change the text. GitHub stats are fetched live.
Run: python build_card.py   (standard library only)
"""
import datetime as dt
import json
import os
import pathlib
import urllib.request
from html import escape

USER = "Pranaavvvv"
HERE = pathlib.Path(__file__).parent
COLS = 66  # characters per info row


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-card"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request("https://api.github.com" + path, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def uptime(created):
    start = dt.date.fromisoformat(created[:10])
    today = dt.datetime.now(dt.timezone.utc).date()
    months = (today.year - start.year) * 12 + today.month - start.month
    months -= today.day < start.day
    parts = [(months // 12, "year"), (months % 12, "month")]
    return ", ".join(f"{n} {u}{'s' * (n != 1)}" for n, u in parts if n) + " on GitHub"


user = api(f"/users/{USER}")
commits = api(f"/search/commits?q=author:{USER}&per_page=1")["total_count"]

# (key, value) is a row, a plain string is a section heading, None is a gap
INFO = [
    "pranav@dharwadkar",
    ("Role", "Data Science Intern"),
    ("Host", "Houlihan Lokey"),
    ("Location", "Mumbai, India"),
    ("Uptime", uptime(user["created_at"])),
    ("Education", "B.Tech IT, Honors in DevOps, DJSCE 2027"),
    ("IDE", "VS Code"),
    None,
    ("Languages", "Python, Rust, Go, Java, TypeScript, C++"),
    ("Stack.ML", "PyTorch, XGBoost, Optuna, LangGraph"),
    ("Stack.Infra", "Docker, Kubernetes, AWS, Redis"),
    ("Hobbies", "Writing blogs and poetry"),
    None,
    "Projects",
    ("Vexa", "Vector database in Rust"),
    ("RaftKV", "Distributed key-value store in Rust"),
    ("Epoch", "Real-time ML feature store in Go"),
    ("NeuralFlow", "Autonomous AutoML orchestrator"),
    None,
    "Contact",
    ("Portfolio", "pranaavvvvv-delta.vercel.app"),
    ("LinkedIn", "pranav-dharwadkar-7051b4293"),
    None,
    "GitHub Stats",
    [("Repos", user["public_repos"]), ("Commits", commits), ("Followers", user["followers"])],
]


def span(cls, text):
    return f'<tspan class="{cls}">{escape(text)}</tspan>'


def row(key, value, width):
    value = f"{value:,}" if isinstance(value, int) else value
    dots = width - len(key) - len(value) - 3
    if dots < 2:
        raise ValueError(f"Row too long: {key}: {value}")
    return span("k", key) + span("d", ": " + "." * dots + " ") + span("v", value)


def info_line(item):
    if isinstance(item, str):
        return span("h", item) + span("d", " " + "─" * (COLS - len(item) - 1))
    if isinstance(item, tuple):
        return span("d", ". ") + row(*item, COLS - 2)
    total = COLS - 2 - 3 * (len(item) - 1)
    width, slack = divmod(total, len(item))
    cells = [row(k, v, width + (slack if i == 0 else 0)) for i, (k, v) in enumerate(item)]
    return span("d", ". ") + span("d", " | ").join(cells)


def text(x, y, width, body):
    # textLength keeps the columns aligned whatever monospace font the viewer has
    body = body.replace("<tspan class", "\0").replace(" ", "\u00a0").replace("\0", "<tspan class")
    return f'<text x="{x}" y="{y}" textLength="{width:.1f}">{body}</text>'


def portrait_line(chars, colors):
    out, i = "", 0
    while i < len(chars):
        j = i
        while j < len(chars) and colors[j] == colors[i]:
            j += 1
        out += span({"o": "o", "g": "g"}.get(colors[i], "w"), chars[i:j])
        i = j
    return out


art = (HERE / "portrait.txt").read_text().splitlines()
tint = (HERE / "portrait-colors.txt").read_text().splitlines()
LINE = 20
H = LINE * len(INFO) + 40
top = (H - 8.7 * len(art)) / 2 + 7
art_svg = "\n".join(
    text(22, round(top + 8.7 * i, 1), 4.75 * len(a), portrait_line(a, c.ljust(len(a))))
    for i, (a, c) in enumerate(zip(art, tint)) if a.strip()
)
info_svg = "\n".join(
    text(452, 35 + LINE * i, 8 * COLS, info_line(it)) for i, it in enumerate(INFO) if it
)
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1004" height="{H}" viewBox="0 0 1004 {H}" role="img" aria-label="Terminal-style profile card for Pranav Dharwadkar">
<style>
text {{ font-family: Consolas, Menlo, "DejaVu Sans Mono", "Liberation Mono", monospace; white-space: pre }}
.art {{ font-size: 8.4px }} .info {{ font-size: 14.5px }}
.h {{ fill: #e6edf3; font-weight: bold }} .k {{ fill: #ffa657 }} .v {{ fill: #a5d6ff }} .d {{ fill: #616e7f }}
.w {{ fill: #dbe2ea }} .o {{ fill: #f0a35e }} .g {{ fill: #4a5563 }}
</style>
<rect width="1004" height="{H}" rx="14" fill="#161b22"/>
<g class="art">
{art_svg}
</g>
<g class="info">
{info_svg}
</g>
</svg>
"""
(HERE / "card.svg").write_text(svg, encoding="utf-8", newline="\n")
print("card.svg written")
