import html
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

USERNAME = "Ruihan11"
MAX_PRS_ON_CARD = 3

ROOT = Path(__file__).resolve().parent.parent
REPOS_FILE = ROOT / "repos.txt"
README = ROOT / "README.md"
CARDS_DIR = ROOT / "cards"
START, END = "<!-- PR_HISTORY:START -->", "<!-- PR_HISTORY:END -->"

THEMES = {
    "light": {
        "bg": "#ffffff",
        "border": "#d1d9e0",
        "divider": "#eaeef2",
        "text": "#1f2328",
        "muted": "#59636e",
        "link": "#0969da",
        "purple": "#8250df",
        "pill_bg": "#fbefff",
        "pill_border": "#d8b9ff",
    },
    "dark": {
        "bg": "#0d1117",
        "border": "#30363d",
        "divider": "#21262d",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "link": "#4493f8",
        "purple": "#a371f7",
        "pill_bg": "#211933",
        "pill_border": "#4c3575",
    },
}

ICON_REPO = (
    "M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5"
    "a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 "
    "0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25"
    "a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087"
    "a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"
)
ICON_MERGE = (
    "M5.45 5.154A4.25 4.25 0 0 0 9.25 7.5h1.378a2.251 2.251 0 1 1 0 1.5H9.25"
    "A5.734 5.734 0 0 1 5 7.123v3.505a2.25 2.25 0 1 1-1.5 0V5.372a2.25 2.25 0 1 1 "
    "1.95-.218ZM4.25 13.5a.75.75 0 1 0 0-1.5.75.75 0 0 0 0 1.5Zm8.5-4.5a.75.75 0 1 0 "
    "0-1.5.75.75 0 0 0 0 1.5ZM5 3.25a.75.75 0 1 0 0 .005V3.25Z"
)
ICON_STAR = (
    "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 "
    "2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79"
    "l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 "
    ".25Zm0 2.445L6.615 5.5a.75.75 0 0 1-.564.41l-3.097.45 2.24 2.184a.75.75 0 0 1 "
    ".216.664l-.528 3.084 2.769-1.456a.75.75 0 0 1 .698 0l2.77 1.456-.53-3.084a.75.75 "
    "0 0 1 .216-.664l2.24-2.183-3.096-.45a.75.75 0 0 1-.564-.41L8 2.694Z"
)


def api_get(url: str) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-updater",
    }
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def load_repos() -> list[str]:
    repos = []
    for raw in REPOS_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if line:
            repos.append(line)
    return repos


def fetch_repo_data(repo: str) -> dict:
    meta = api_get(f"https://api.github.com/repos/{repo}")
    q = urllib.parse.quote(f"is:pr is:merged author:{USERNAME} repo:{repo}")
    search = api_get(
        f"https://api.github.com/search/issues?q={q}&sort=updated&order=desc&per_page=100"
    )
    items = search.get("items", [])
    items.sort(
        key=lambda x: (x.get("pull_request") or {}).get("merged_at")
        or x.get("closed_at")
        or x["created_at"],
        reverse=True,
    )
    return {
        "repo": repo,
        "stars": meta.get("stargazers_count", 0),
        "total": search.get("total_count", len(items)),
        "prs": items,
    }


def fmt_stars(n: int) -> str:
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return str(n)


def char_units(ch: str) -> float:
    if ord(ch) > 0x2E80:
        return 1.75
    if ch in "ilI1.,:;|!'` ":
        return 0.52
    if ch in "mwMW@":
        return 1.35
    if ch.isupper():
        return 1.1
    return 0.92


def truncate(text: str, max_units: float) -> str:
    clean = " ".join(text.split())
    acc = 0.0
    for idx, ch in enumerate(clean):
        w = char_units(ch)
        if acc + w > max_units:
            return clean[: max(0, idx - 1)].rstrip() + "…"
        acc += w
    return clean


def slugify(repo: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "__", repo.replace("/", "__"))


def render_card_svg(data: dict, theme_name: str) -> str:
    c = THEMES[theme_name]
    owner, name = data["repo"].split("/", 1)
    stars_str = fmt_stars(data["stars"])
    star_icon_x = 424 - len(stars_str) * 6.4 - 18

    total = data["total"]
    pr_label = f"{total} merged PR" if total == 1 else f"{total} merged PRs"
    pill_w = round(24 + sum(char_units(ch) for ch in pr_label) * 6.8 + 12)

    prs = data["prs"]
    latest_date = ""
    if prs:
        latest_date = (
            (prs[0].get("pull_request") or {}).get("merged_at")
            or prs[0].get("closed_at")
            or prs[0]["created_at"]
        )[:10]

    pr_rows = []
    for idx, pr in enumerate(prs[:MAX_PRS_ON_CARD]):
        y = 97 + idx * 23
        num_str = f"#{pr['number']}"
        max_title_units = 52.0 - len(num_str) * 1.05
        title = html.escape(truncate(pr["title"], max_title_units))
        pr_rows.append(
            f'  <g transform="translate(16, {y - 10}) scale(0.75)">'
            f'<path fill="{c["purple"]}" d="{ICON_MERGE}"/></g>\n'
            f'  <text x="34" y="{y}" clip-path="url(#pr-clip)" class="pr-row">'
            f'<tspan class="pr-num" fill="{c["muted"]}">{num_str}</tspan>'
            f'<tspan dx="5" fill="{c["text"]}">{title}</tspan></text>'
        )

    if not pr_rows:
        pr_rows.append(
            f'  <text x="16" y="97" class="meta" fill="{c["muted"]}">No merged PRs yet</text>'
        )

    latest_el = (
        f'  <text x="424" y="56.5" text-anchor="end" class="meta" fill="{c["muted"]}">'
        f"Latest · {latest_date}</text>"
        if latest_date
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="440" height="162" viewBox="0 0 440 162" role="img" aria-label="{html.escape(data['repo'])} merged PRs">
  <defs>
    <clipPath id="repo-clip"><rect x="38" y="10" width="318" height="26"/></clipPath>
    <clipPath id="pr-clip"><rect x="34" y="78" width="390" height="78"/></clipPath>
  </defs>
  <style>
    .repo {{ font: 14px -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }}
    .repo-name {{ font-weight: 600; }}
    .pill {{ font: 600 11.5px -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }}
    .meta {{ font: 11.5px -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }}
    .pr-row {{ font: 12px -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }}
    .pr-num {{ font: 500 11.5px ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace; }}
  </style>
  <rect x="0.5" y="0.5" width="439" height="161" rx="6" fill="{c['bg']}" stroke="{c['border']}"/>

  <g transform="translate(16, 16)">
    <path fill="{c['muted']}" d="{ICON_REPO}"/>
  </g>
  <text x="38" y="28.5" clip-path="url(#repo-clip)" class="repo"><tspan fill="{c['muted']}">{html.escape(owner)}/</tspan><tspan class="repo-name" fill="{c['link']}">{html.escape(name)}</tspan></text>

  <g transform="translate({star_icon_x:.1f}, 17) scale(0.875)">
    <path fill="{c['muted']}" d="{ICON_STAR}"/>
  </g>
  <text x="424" y="28.5" text-anchor="end" class="meta" fill="{c['muted']}">{stars_str}</text>

  <rect x="16" y="42" width="{pill_w}" height="21" rx="10.5" fill="{c['pill_bg']}" stroke="{c['pill_border']}"/>
  <g transform="translate(24, 46.5) scale(0.75)">
    <path fill="{c['purple']}" d="{ICON_MERGE}"/>
  </g>
  <text x="40" y="56.5" class="pill" fill="{c['purple']}">{html.escape(pr_label)}</text>
{latest_el}

  <line x1="16" y1="74" x2="424" y2="74" stroke="{c['divider']}" stroke-width="1"/>

{chr(10).join(pr_rows)}
</svg>
"""


def render_readme_block(repos: list[str]) -> str:
    rows = []
    for i in range(0, len(repos), 2):
        pair = repos[i : i + 2]
        links = []
        for repo in pair:
            slug = slugify(repo)
            url = f"https://github.com/{repo}/pulls?q=is%3Apr+is%3Amerged+author%3A{USERNAME}"
            links.append(
                f'  <a href="{url}">'
                f"<picture>"
                f'<source media="(prefers-color-scheme: dark)" srcset="./cards/{slug}-dark.svg">'
                f'<source media="(prefers-color-scheme: light)" srcset="./cards/{slug}-light.svg">'
                f'<img src="./cards/{slug}-light.svg" width="49%" alt="{html.escape(repo)} merged PRs">'
                f"</picture></a>"
            )
        rows.append("<p>\n" + "\n".join(links) + "\n</p>")
    return "\n".join(rows)


def main() -> None:
    repos = load_repos()
    CARDS_DIR.mkdir(exist_ok=True)

    keep_files = set()
    for repo in repos:
        data = fetch_repo_data(repo)
        slug = slugify(repo)
        for theme in ("light", "dark"):
            filename = f"{slug}-{theme}.svg"
            keep_files.add(filename)
            (CARDS_DIR / filename).write_text(
                render_card_svg(data, theme), encoding="utf-8"
            )

    for existing in CARDS_DIR.glob("*.svg"):
        if existing.name not in keep_files:
            existing.unlink()

    content = README.read_text(encoding="utf-8")
    replacement = f"{START}\n{render_readme_block(repos)}\n{END}"
    updated, count = re.subn(
        rf"{re.escape(START)}.*?{re.escape(END)}",
        lambda _: replacement,
        content,
        flags=re.DOTALL,
    )
    if count != 1:
        raise RuntimeError(f"Expected one {START} ... {END} block in README.md")
    README.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
