"""Build the profile cards and snapshots from GitHub's public data, using the stdlib."""

from collections import Counter
from datetime import date, datetime, timezone
from decimal import Decimal
from html import escape
from http.client import IncompleteRead
import json
import os
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from contribution_calendar import calendar_days, complete_weeks

OWNER = "DansLeon2"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
REPOSITORIES = f"users/{OWNER}/repos?type=owner&per_page=100"
CALENDAR_URL = f"https://github.com/users/{OWNER}/contributions"
INK, MUTED, BLUE, LILAC = "#F1F0EE", "#ADB5C5", "#A2CAED", "#B2A6F5"
MONTHS = "ene feb mar abr may jun jul ago sept oct nov dic".split()


def fetch(request: Request) -> bytes:
    for attempt in range(3):
        delay = 2 ** attempt
        try:
            with urlopen(request, timeout=30) as response:
                return response.read()
        except HTTPError as exc:
            retry_after = exc.headers.get("Retry-After", "")
            if exc.code not in (408, 429, 500, 502, 503, 504) and not (exc.code == 403 and retry_after):
                raise
            if retry_after.isdecimal():
                delay = max(delay, int(retry_after))
            if attempt == 2 or delay > 60:
                raise
        except (ConnectionError, TimeoutError, URLError, IncompleteRead):
            # RemoteDisconnected can be raised directly while waiting for the HTTP status line.
            if attempt == 2:
                raise
        time.sleep(delay)


def api(path: str):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "DansLeon2-profile",
               "X-GitHub-Api-Version": "2022-11-28"}
    if token := os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    return json.loads(fetch(Request(f"https://api.github.com/{path}", headers=headers)))


def collect(as_of: date) -> dict:
    repositories = []
    page = 1
    while True:
        batch = api(f"{REPOSITORIES}&page={page}")
        if not isinstance(batch, list):
            raise ValueError("La lista de repositorios de GitHub no es válida")
        repositories.extend(r for r in batch if not r["private"] and not r["fork"]
                            and r["owner"]["login"].casefold() == OWNER.casefold())
        if len(batch) < 100:
            break
        page += 1
    repositories.sort(key=lambda r: r["name"].casefold())
    if len({r["name"].casefold() for r in repositories}) != len(repositories):
        raise ValueError("La paginación de GitHub repitió un repositorio")

    totals = Counter()
    evidence = []
    for repo in repositories:
        # Serial requests also avoid bursts against GitHub's secondary rate limit.
        values = api(f"repos/{OWNER}/{repo['name']}/languages")
        if not isinstance(values, dict) or any(type(v) is not int or v < 0 for v in values.values()):
            raise ValueError(f"Recuento de bytes inválido para {repo['name']}")
        totals.update(values)
        evidence.append({"name": repo["name"], "url": repo["html_url"],
                         "stars": repo["stargazers_count"], "language_bytes": values})
    return {"owner": OWNER, "updated_at": as_of.isoformat(), "source": f"https://api.github.com/{REPOSITORIES}",
            "scope": "Repositorios públicos propios, excluidos los forks. Distribución por bytes de GitHub Linguist.",
            "public_repositories": len(repositories), "stars": sum(r["stargazers_count"] for r in repositories),
            "languages": dict(totals.most_common()), "repositories": evidence}


def collect_calendar(as_of: date) -> dict:
    # This page is fetched as a signed-out visitor even when REST has an Actions token.
    request = Request(CALENDAR_URL, headers={"Accept": "text/html", "User-Agent": "DansLeon2-profile",
                                             "Accept-Language": "en-US,en;q=0.9"})
    days = calendar_days(fetch(request).decode("utf-8"), as_of)
    return {"owner": OWNER, "as_of": as_of.isoformat(), "source": CALENDAR_URL, "days": days}


def es_date(day: date, year=True) -> str:
    short = f"{day.day} {MONTHS[day.month - 1]}"
    return f"{short} {day.year}" if year else short


def text(x, y, value, size=16, fill=MUTED, **attributes):
    attrs = "".join(f' {key.replace("_", "-")}="{escape(str(val), quote=True)}"' for key, val in attributes.items())
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}"{attrs}>{escape(str(value))}</text>'


def card(title, subtitle, description, body, footer):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="380" height="266" viewBox="0 0 380 266" '
            f'role="img" xml:lang="es" aria-labelledby="title desc">\n'
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>\n'
            '<rect x="1" y="1" width="378" height="264" rx="18" fill="#0B0D12" stroke="#303644"/>\n'
            '<g aria-hidden="true" fill="none" stroke-width="1.5"><circle cx="347" cy="34" r="10" '
            f'stroke="#465060"/><path d="M347 24a10 10 0 0 1 0 20" stroke="{LILAC}"/></g>\n'
            '<g font-family="Inter,Segoe UI,Arial,sans-serif">'
            + text(22, 39, title, 25, INK, font_weight=650) + text(22, 64, subtitle, 16)
            + '<path d="M22 78H358M22 228H358" stroke="#292F3B"/>\n' + body
            + text(22, 252, footer, 15) + '</g></svg>\n')


def stats_card(snapshot):
    count, stars = snapshot["public_repositories"], snapshot["stars"]
    body = (text(24, 151, count, 44, BLUE, font_weight=650) + text(24, 180, "Repositorios")
            + '<path d="M201 111V187" stroke="#292F3B"/>'
            + text(226, 151, stars, 44, LILAC, font_weight=650) + text(226, 180, "Estrellas"))
    label = es_date(date.fromisoformat(snapshot["updated_at"]))
    return card("Repositorios públicos", "Proyectos propios, excluidos los forks",
                f"{count} repositorios públicos propios y {stars} estrellas recibidas al {label}.",
                body, f"Datos del {label} · UTC")


def language_card(snapshot):
    languages = Counter(snapshot["languages"])
    total = sum(languages.values())
    rows = languages.most_common(5) if total else []
    other = total - sum(value for _, value in rows)
    if other:
        rows.append(("Otros", other))
    body, details = "", []
    colors = (BLUE, LILAC, "#C6BDD9", "#91ACCA", "#C0C7D4", "#A2ACBB")
    for i, (name, value) in enumerate(rows):
        share = Decimal(100 * value) / total
        percent = f"{share:.1f}".replace(".", ",") + " %"
        y = 100 + i * 23
        body += (text(22, y, name, 16, INK)
                 + f'<rect x="149" y="{y - 8}" width="125" height="6" rx="3" fill="#262C38"/>'
                 + f'<rect x="149" y="{y - 8}" width="{share * Decimal("1.25"):.3f}" '
                   f'height="6" rx="3" fill="{colors[i]}"/>'
                 + text(358, y, percent, 16, INK, text_anchor="end") + "\n")
        details.append(f"{name}, {percent} ({value} bytes)")
    if not rows:
        body = text(22, 145, "Sin bytes de lenguaje registrados.")
    cutoff = es_date(date.fromisoformat(snapshot["updated_at"]))
    return card("Lenguajes", "Por bytes de código · GitHub Linguist",
                "Distribución de los repositorios públicos propios. " + ". ".join(details),
                body, f"Datos del {cutoff} · UTC")


def activity_card(calendar):
    weeks = complete_weeks(calendar)
    baseline, spacing = 190, 14
    body = ""
    for tick in (0, 2, 4, 7):
        y = baseline - spacing * tick
        body += (text(27, y + 5, tick, 15, text_anchor="end")
                 + f'<path d="M40 {y}H358" stroke="#2B3240"/>\n')
    details = []
    for index, (start, end, active) in enumerate(weeks):
        x = 43 + index * 20
        title = f"{start} a {end}, {active} {'día activo' if active == 1 else 'días activos'}"
        details.append(title)
        height = active * spacing
        if active:
            mark = f'<rect x="{x}" y="{baseline - height}" width="12" height="{height}" rx="3" fill="{BLUE}"/>'
        else:
            mark = f'<path d="M{x + 3} {baseline}h6" stroke="{LILAC}" stroke-width="2" stroke-linecap="round"/>'
        body += f'<g><title>{title}</title>{mark}</g>\n'
    for index, x, anchor in ((0, 41, "start"), (8, 209, "middle"), (15, 358, "end")):
        body += text(x, 214, es_date(weeks[index][0], year=False), 15, text_anchor=anchor)
    span = f"{es_date(weeks[0][0])} – {es_date(weeks[-1][1])}"
    return card("Actividad semanal", "Días con contribuciones · 16 semanas",
                "Semanas completas de lunes a domingo, escala de cero a siete días. " + ". ".join(details),
                body, span + " · lun–dom")


def write_outputs(outputs, directory):
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory) as temp:
        staging = Path(temp)
        for name, content in outputs.items():
            (staging / name).write_text(content, encoding="utf-8", newline="\n")
            if (directory / name).is_file():
                copyfile(directory / name, staging / (name + ".previous"))
        replaced = []
        try:
            for name in outputs:
                (staging / name).replace(directory / name)
                replaced.append(name)
        except OSError:
            for name in reversed(replaced):
                backup = staging / (name + ".previous")
                if backup.exists():
                    backup.replace(directory / name)
                else:
                    (directory / name).unlink()
            raise


def update(as_of: date, directory: Path = ASSETS):
    snapshot = collect(as_of)
    calendar = collect_calendar(as_of)
    outputs = {"stats.json": json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n",
               "calendar.json": json.dumps(calendar, ensure_ascii=False, indent=2) + "\n",
               "stats.svg": stats_card(snapshot), "languages.svg": language_card(snapshot),
               "activity.svg": activity_card(calendar)}
    write_outputs(outputs, directory)
    print(f"{snapshot['public_repositories']} repositorios, {len(snapshot['languages'])} lenguajes "
          f"y {len(calendar['days'])} días de calendario al {as_of} UTC.")


if __name__ == "__main__":
    update(datetime.now(timezone.utc).date())
