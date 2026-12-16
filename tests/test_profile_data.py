import io
import sys
import tempfile
import unittest
from datetime import date, timedelta
from http.client import RemoteDisconnected
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import update_stats as stats


TODAY = date(2026, 12, 16)
FIRST = date(2025, 12, 14)
ACTIVE = {FIRST: 1, date(2026, 12, 13): 12, date(2026, 12, 14): 2}


def calendar_html():
    cells, tips = [], []
    for index in range((TODAY - FIRST).days + 1):
        day = FIRST + timedelta(days=index)
        count = ACTIVE.get(day, 0)
        ordinal = {1: "st", 2: "nd", 3: "rd"}.get(day.day % 10, "th")
        if 11 <= day.day <= 13:
            ordinal = "th"
        cells.append(f'<td data-date="{day}" id="day-{index}"></td>')
        label = f'{count or "No"} contribution{"s" if count != 1 else ""}'
        tips.append(f'<tool-tip for="day-{index}">{label} on {day:%B} {day.day}{ordinal}.</tool-tip>')
    return ('<h2 id="js-contribution-activity-description">15 contributions in the last year</h2>'
            + "".join(reversed(cells)) + "".join(tips))


def repository(name, owner="DansLeon2", *, fork=False, private=False):
    return {"name": name, "owner": {"login": owner}, "private": private, "fork": fork,
            "html_url": f"https://github.com/{owner}/{name}", "stargazers_count": 3}


class ProfileDataTests(unittest.TestCase):
    def test_retries_the_connection_failure_seen_in_actions(self):
        responses = [RemoteDisconnected("closed"), io.BytesIO(b'{"Python": 42}')]
        with patch.object(stats, "urlopen", side_effect=responses), patch.object(stats.time, "sleep"):
            self.assertEqual(stats.api("repos/DansLeon2/DansLeon2/languages"), {"Python": 42})

    def test_only_public_owned_nonfork_repository_bytes_are_aggregated(self):
        listing = [repository("one"), repository("two"), repository("fork", fork=True),
                   repository("secret", private=True), repository("other", owner="AnotherUser")]
        def public_api(path):
            if path.startswith("users/"):
                return listing
            return {"repos/DansLeon2/one/languages": {"Python": 18, "Java": 2},
                    "repos/DansLeon2/two/languages": {"Java": 10}}[path]
        with patch.object(stats, "api", side_effect=public_api):
            result = stats.collect(TODAY)
        self.assertEqual((result["public_repositories"], result["stars"]), (2, 6))
        self.assertEqual(result["languages"], {"Python": 18, "Java": 12})

    def test_public_calendar_pairs_exact_counts_to_dates_without_authentication(self):
        def public_page(request, **kwargs):
            self.assertFalse(request.has_header("Authorization"))
            return io.BytesIO(calendar_html().encode())
        with patch.dict(stats.os.environ, {"GH_TOKEN": "test-placeholder"}), patch.object(stats, "urlopen", public_page):
            result = stats.collect_calendar(TODAY)
        self.assertEqual((result["owner"], result["as_of"], len(result["days"])), ("DansLeon2", str(TODAY), 368))
        self.assertEqual(result["days"][0], {"date": "2025-12-14", "count": 1})
        self.assertEqual(result["days"][-4:], [{"date": "2026-12-13", "count": 12},
                                               {"date": "2026-12-14", "count": 2},
                                               {"date": "2026-12-15", "count": 0},
                                               {"date": "2026-12-16", "count": 0}])

    def test_incomplete_or_inconsistent_calendar_preserves_previous_files(self):
        complete = calendar_html()
        cases = {
            "missing tooltip": complete.replace('for="day-5"', 'for="missing"'),
            "duplicate date": complete.replace('data-date="2026-02-10"', 'data-date="2026-02-11"'),
            "missing start": complete.replace('data-date="2025-12-14"', 'data-absent="2025-12-14"'),
            "missing zero day": complete.replace('data-date="2026-02-11"', 'data-absent="2026-02-11"'),
            "wrong total": complete.replace('15 contributions in the last year', '16 contributions in the last year'),
            "wrong tooltip date": complete.replace('December 14th.', 'March 14th.', 1),
        }
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            expected = {name: name.encode() for name in
                        ("stats.json", "stats.svg", "languages.svg", "activity.svg", "calendar.json")}
            for name, content in expected.items():
                (directory / name).write_bytes(content)
            for case, html in cases.items():
                with (
                    self.subTest(case=case),
                    patch.object(stats, "api", return_value=[]),
                    patch.object(stats, "urlopen", return_value=io.BytesIO(html.encode())),
                ):
                    with self.assertRaises(ValueError):
                        stats.update(TODAY, directory)
                    self.assertEqual({p.name: p.read_bytes() for p in directory.iterdir()}, expected)

    def test_rollback_preserves_previous_snapshot_if_a_destination_is_unwritable(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "previous.json").write_bytes(b"working")
            (directory / "blocked.svg").mkdir()
            with self.assertRaises(OSError):
                stats.write_outputs({"previous.json": "changed", "new.svg": "new", "blocked.svg": "bad"}, directory)
            self.assertEqual((directory / "previous.json").read_bytes(), b"working")
            self.assertEqual({p.name for p in directory.iterdir()}, {"previous.json", "blocked.svg"})

    def test_activity_counts_days_and_excludes_an_in_progress_sunday(self):
        with patch.object(stats, "urlopen", return_value=io.BytesIO(calendar_html().encode())):
            calendar = stats.collect_calendar(TODAY)
        weeks = stats.complete_weeks(calendar)
        self.assertEqual(len(weeks), 16)
        self.assertEqual(weeks[0][:2], (date(2026, 8, 24), date(2026, 8, 30)))
        self.assertEqual(weeks[-1], (date(2026, 12, 7), date(2026, 12, 13), 1))
        self.assertEqual(sum(week[2] for week in weeks), 1)
        calendar["as_of"] = "2026-12-13"
        self.assertEqual(stats.complete_weeks(calendar)[-1], (date(2026, 11, 30), date(2026, 12, 6), 0))

    def test_language_percentages_use_all_bytes_including_the_other_languages(self):
        counts = {"A": 50, "B": 20, "C": 10, "D": 6, "E": 5, "F": 5, "G": 4}
        snapshot = {"languages": counts, "updated_at": str(TODAY)}
        card = ElementTree.fromstring(stats.language_card(snapshot))
        labels = [node.text for node in card.findall(".//{*}text")]
        self.assertIn("50,0 %", labels)
        self.assertIn("Otros", labels)
        self.assertIn("9,0 %", labels)
        snapshot["languages"] = {}
        self.assertNotIn("%", "".join(ElementTree.fromstring(stats.language_card(snapshot)).itertext()))


if __name__ == "__main__":
    unittest.main()
