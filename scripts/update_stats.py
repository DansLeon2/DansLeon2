"""Build monochrome profile cards from public GitHub API data. Python stdlib only."""
from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

OWNER = "DansLeon2"
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
PALETTE = ["#F0F6FC", "#B1BAC4", "#6E7681", "#B1BAC4", "#6E7681", "#F0F6FC"]


def api(path: str):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "DansLeon2-profile", "X-GitHub-Api-Version": "2022-11-28"}
    if token := os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(3):
        try:
            with urlopen(Request(f"https://api.github.com/{path}", headers=headers), timeout=30) as response:
                return json.load(response)
        except (HTTPError, URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def collect():
    repositories = []
    page = 1
    while True:
        batch = api(f"users/{OWNER}/repos?type=owner&per_page=100&page={page}")
        repositories.extend(r for r in batch if not r["private"] and not r["fork"])
        if len(batch) < 100:
            break
        page += 1
    repositories.sort(key=lambda r: r["name"].lower())
    with ThreadPoolExecutor(max_workers=4) as pool:
        languages = list(pool.map(lambda r: api(f"repos/{OWNER}/{r['name']}/languages"), repositories))
    totals = Counter()
    evidence = []
    for repo, values in zip(repositories, languages):
        totals.update(values)
        evidence.append({"name": repo["name"], "url": repo["html_url"], "stars": repo["stargazers_count"], "language_bytes": values})
    # No files are replaced until every API request has succeeded.
    return {"owner": OWNER, "updated_at": datetime.now(timezone.utc).date().isoformat(),
            "source": f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100",
            "scope": "Public owned repositories, excluding forks. Language shares are GitHub Linguist bytes, not skill or time.",
            "public_repositories": len(repositories), "stars": sum(r["stargazers_count"] for r in repositories),
            "languages": dict(totals.most_common()), "repositories": evidence}


def text(x, y, value, size=13, fill="#B1BAC4", **attributes):
    attrs = " ".join(f'{key.replace("_", "-")}="{escape(str(val), quote=True)}"' for key, val in attributes.items())
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" {attrs}>{escape(str(value))}</text>'


def card(title, description, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="420" height="244" viewBox="0 0 420 244" role="img" aria-labelledby="title desc">'
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>'
            '<rect x=".5" y=".5" width="419" height="243" rx="10" fill="#0D1117" stroke="#30363D"/>'
            '<g font-family="ui-monospace,SFMono-Regular,Consolas,monospace">'
            f'{text(24, 31, title, 13, "#F0F6FC", letter_spacing=1.4)}'
            '<path d="M24 46H396" stroke="#30363D"/>' + body + '</g></svg>\n')


def render(snapshot):
    ASSETS.mkdir(exist_ok=True)
    date = snapshot["updated_at"]
    repo_count, stars = snapshot["public_repositories"], snapshot["stars"]
    body = text(24, 94, f"{repo_count:02}", 36, "#F0F6FC") + text(24, 118, "public repositories")
    body += text(235, 94, f"{stars:02}", 36, "#F0F6FC") + text(235, 118, "stars received")
    body += '<path d="M24 143H396" stroke="#30363D"/>'
    body += text(24, 168, "SOURCE  /  GITHUB PUBLIC API", 11)
    body += text(24, 189, "SCOPE   /  OWNED REPOS, NO FORKS", 11)
    body += text(24, 221, f"LAST SYNC  {date} UTC", 11)
    stats = card("DEVELOPER STATISTICS", f"{repo_count} public owned repositories and {stars} stars, updated {date} UTC.", body)

    languages = Counter(snapshot["languages"])
    total = sum(languages.values())
    entries = languages.most_common(5)
    other = total - sum(value for _, value in entries)
    if other:
        entries.append(("Other", other))
    body = ""
    cursor = 24
    for index, (name, value) in enumerate(entries):
        width = 372 * value / total if total else 0
        body += f'<rect x="{cursor:.3f}" y="63" width="{width:.3f}" height="9" fill="{PALETTE[index]}"/>'
        cursor += width
        y = 101 + index * 17
        body += f'<rect x="24" y="{y - 8}" width="6" height="6" fill="{PALETTE[index]}"/>'
        body += text(39, y, name, 12) + text(396, y, f"{100 * value / total:.1f}%", 12, text_anchor="end")
    if not entries:
        body += text(24, 110, "No public language bytes yet.")
    body += text(24, 221, f"CODE BYTES / {date} UTC", 11)
    language_card = card("LANGUAGE MAP", "Public repository language distribution by GitHub Linguist bytes. " + ", ".join(f"{name}: {value} bytes" for name, value in entries), body)
    for name, content in (("stats.svg", stats), ("languages.svg", language_card), ("stats.json", json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n")):
        destination = ASSETS / name
        temporary = destination.with_suffix(destination.suffix + ".tmp")
        temporary.write_text(content, encoding="utf-8", newline="\n")
        temporary.replace(destination)


if __name__ == "__main__":
    snapshot = collect()
    render(snapshot)
    print(f"Updated public snapshot: {snapshot['public_repositories']} repositories; {len(snapshot['languages'])} languages; {snapshot['updated_at']} UTC.")
