import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

USERNAME = "Ruihan11"
REPOS = [
    "fla-org/flash-linear-attention",
    "modelscope/ms-swift",
    "tile-ai/TileOPs",
    "tile-ai/tilelang",
]
MAX_PER_REPO = 5  # Set to None to show all merged PRs
README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- PR_HISTORY:START -->", "<!-- PR_HISTORY:END -->"


def fetch_merged_prs(repo: str) -> tuple[int, list[dict]]:
    q = urllib.parse.quote(f"is:pr is:merged author:{USERNAME} repo:{repo}")
    url = f"https://api.github.com/search/issues?q={q}&sort=updated&order=desc&per_page=100"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-updater",
    }
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    items = data.get("items", [])
    items.sort(
        key=lambda x: (x.get("pull_request") or {}).get("merged_at")
        or x.get("closed_at")
        or x["created_at"],
        reverse=True,
    )
    return data.get("total_count", len(items)), items


def render() -> str:
    blocks = ["### Open Source PRs"]
    for repo in REPOS:
        total, prs = fetch_merged_prs(repo)
        if not total:
            continue
        lines = [f"**[{repo}](https://github.com/{repo})** ({total})"]
        shown = prs[:MAX_PER_REPO] if MAX_PER_REPO else prs
        for pr in shown:
            date = (
                (pr.get("pull_request") or {}).get("merged_at")
                or pr.get("closed_at")
                or pr["created_at"]
            )[:10]
            title = " ".join(pr["title"].split())
            lines.append(f"- `{date}` [#{pr['number']}]({pr['html_url']}) {title}")
        if MAX_PER_REPO and total > MAX_PER_REPO:
            all_url = f"https://github.com/{repo}/pulls?q=is%3Apr+is%3Amerged+author%3A{USERNAME}"
            lines.append(f"- ... [view all {total} PRs →]({all_url})")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def main() -> None:
    content = README.read_text(encoding="utf-8")
    replacement = f"{START}\n{render()}\n{END}"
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
