"""Read the dates and counts that GitHub displays on a signed-out user's calendar."""

from calendar import month_name
from datetime import date, timedelta
from html.parser import HTMLParser
import re


class _ContributionTable(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.labels = {}
        self.heading = ""
        self.capture = None
        self.parts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs:
            key = attrs.get("id")
            if not key or key in self.cells:
                raise ValueError("Celda del calendario sin identificador único")
            self.cells[key] = date.fromisoformat(attrs["data-date"])
        elif tag == "h2" and attrs.get("id") == "js-contribution-activity-description":
            self.capture = (tag, None)
            self.parts = []
        elif tag == "tool-tip" and attrs.get("for"):
            self.capture = (tag, attrs["for"])
            self.parts = []

    def handle_data(self, data):
        if self.capture:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if self.capture and self.capture[0] == tag:
            key = self.capture[1]
            label = " ".join("".join(self.parts).split())
            if key is None:
                self.heading = label
            elif key in self.labels:
                raise ValueError("Dos etiquetas apuntan a la misma celda")
            else:
                self.labels[key] = label
            self.capture = None


def calendar_days(html: str, as_of: date) -> list[dict]:
    table = _ContributionTable()
    table.feed(html)
    table.close()
    heading = re.fullmatch(r"(No|[\d,]+) contributions? in the last year", table.heading)
    if not heading:
        raise ValueError("Falta el total anual del calendario público de GitHub")
    expected = 0 if heading[1] == "No" else int(heading[1].replace(",", ""))
    counts = {}
    for key, day in table.cells.items():
        label = table.labels.get(key, "")
        match = re.fullmatch(r"(No|[\d,]+) contributions? on ([A-Za-z]+) (\d{1,2})(?:st|nd|rd|th)\.?", label)
        if not match or match[2] != month_name[day.month] or int(match[3]) != day.day or day in counts:
            raise ValueError(f"Fecha o recuento ambiguo en el calendario del {day}")
        counts[day] = 0 if match[1] == "No" else int(match[1].replace(",", ""))

    # GitHub aligns the first column to Sunday and ends the last at today's UTC date.
    if not 365 <= len(counts) <= 372:
        raise ValueError("El calendario no contiene un año completo")
    first, last = min(counts), max(counts)
    if first.weekday() != 6 or last != as_of or len(counts) != (last - first).days + 1:
        raise ValueError(f"Intervalo incompleto del calendario público: {first} a {last}")
    if sum(counts.values()) != expected:
        raise ValueError("El total por días difiere del total anual mostrado por GitHub")
    return [{"date": day.isoformat(), "count": counts[day]} for day in sorted(counts)]


def complete_weeks(calendar: dict) -> list[tuple[date, date, int]]:
    as_of = date.fromisoformat(calendar["as_of"])
    # Even a Sunday shown in the calendar is still in progress on the day of collection.
    monday = as_of - timedelta(days=as_of.weekday(), weeks=16)
    counts = {date.fromisoformat(day["date"]): day["count"] for day in calendar["days"]}
    weeks = []
    for _ in range(16):
        active = sum(counts[monday + timedelta(days=n)] > 0 for n in range(7))
        weeks.append((monday, monday + timedelta(days=6), active))
        monday += timedelta(weeks=1)
    return weeks
