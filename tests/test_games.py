import json
import math
from datetime import date
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
NS = "{http://www.w3.org/2000/svg}"
NATIVE = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-16 -32 80 80">
<desc>Generated with https://github.com/Platane/snk</desc>
<style>:root{--cb:#123;--ce:#123;--c1:#234;--cs:#456}.c.c0{fill:var(--c1)}
@keyframes s0{0%{transform:translate(0px,-16px)}100%{transform:translate(16px,0px)}}
.s.s0{animation-name:s0}</style>
<rect class="c c0" x="2" y="18" rx="2" ry="2"/>
<rect class="s s0" x="0.8" y="0.8" width="14.4" height="14.4" rx="4.5" ry="4.5"/>
<rect class="s s1" x="1.8" y="1.8" width="12.3" height="12.3" rx="4.1" ry="4.1"/>
</svg>'''


def run_script(name, *args):
    return subprocess.run([sys.executable, str(ROOT / 'scripts' / name), *map(str, args)],
                          capture_output=True, text=True)


class SnakeTests(unittest.TestCase):
    def test_styles_the_real_cells_and_animated_head_without_changing_the_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'github-snake-platane.svg'
            output = Path(tmp) / 'snake.svg'
            source.write_bytes(NATIVE.encode())
            result = run_script('style_snake.py', source, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(source.read_bytes(), NATIVE.encode())
            native, styled = ET.fromstring(NATIVE), ET.parse(output).getroot()
            self.assertEqual(native.find(NS + 'style').text, styled.find(NS + 'style').text)
            for kind in ('c c0', 's s1'):
                self.assertEqual(native.find(f"*[@class='{kind}']").attrib,
                                 styled.find(f"*[@class='{kind}']").attrib)
            head = styled.find(f"{NS}g[@class='s s0']")
            self.assertIsNotNone(head.find("*[@id='snake-eye']"))
            self.assertIn('prefers-reduced-motion', ''.join(styled.itertext()))

    def test_unrecognized_native_input_preserves_last_good_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'input.svg'
            output = Path(tmp) / 'output.svg'
            source.write_text('<svg/>', encoding='utf-8')
            output.write_bytes(b'previous snapshot')
            self.assertNotEqual(run_script('style_snake.py', source, output).returncode, 0)
            self.assertEqual(output.read_bytes(), b'previous snapshot')


class BreakoutTests(unittest.TestCase):
    def render(self, calendar, directory):
        source = directory / 'calendar.json'
        output = directory / 'breakout.svg'
        source.write_text(json.dumps(calendar), encoding='utf-8')
        result = run_script('build_breakout.py', source, output)
        self.assertEqual(result.returncode, 0, result.stderr)
        return output.read_bytes()

    def test_only_positive_observed_dates_in_the_displayed_window_become_bricks(self):
        calendar = {'owner': 'fixture', 'as_of': '2025-03-11', 'source': 'fixture', 'days': [
            {'date': '2024-10-03', 'count': 5}, {'date': '2025-03-09', 'count': 0},
            {'date': '2025-03-10', 'count': 3}, {'date': '2025-03-12', 'count': 0}]}
        with tempfile.TemporaryDirectory() as tmp:
            data = self.render(calendar, Path(tmp))
            self.assertEqual(data, self.render(calendar, Path(tmp)))
        root = ET.fromstring(data)
        dates = {e.get('data-date') for e in root.iter() if e.get('data-date')}
        self.assertEqual(dates, {'2025-03-09', '2025-03-10'})
        brick = root.find(".//*[@class='brick']")
        self.assertEqual((brick.get('data-date'), brick.get('data-count')), ('2025-03-10', '3'))
        css = ''.join(e.text or '' for e in root.iter(NS + 'style'))
        self.assertIn('prefers-reduced-motion', css)
        self.assertIn('prefers-color-scheme', css)
        self.assertIsNone(root.find('.//' + NS + 'script'))

    def test_empty_and_zero_only_windows_remain_readable(self):
        for days in ([], [{'date': '2025-03-11', 'count': 0}]):
            with self.subTest(days=days), tempfile.TemporaryDirectory() as tmp:
                svg = self.render({'owner': 'fixture', 'as_of': '2025-03-11', 'days': days,
                                   'source': 'fixture'}, Path(tmp))
                root = ET.fromstring(svg)
                self.assertIsNone(root.find(".//*[@class='brick']"))
                self.assertIsNotNone(root.find(".//*[@id='ball']"))
                self.assertIsNotNone(root.find(".//*[@id='empty-window']"))

    def test_rallies_touch_only_live_bricks_and_rebound_inside_the_court(self):
        self.assertTrue((ROOT / 'scripts/build_breakout.py').is_file(), 'Missing game generator')
        from scripts import build_breakout as game

        bricks = [game.Brick(date(2025, 3, i), 1, x, y) for i, (x, y) in enumerate(
            [(44, 45), (644, 45), (44, 130), (344, 79), (344, 147)], start=1)]
        frames = game.simulate(bricks)
        live = set(bricks)
        self.assertEqual(frames[-1].event, 'paddle')
        self.assertIn('wall', {frame.event for frame in frames})
        self.assertGreater(sum(frame.event == 'paddle' for frame in frames), 2)
        for i, (a, b) in enumerate(zip(frames, frames[1:]), start=1):
            for coordinate, low, high in ((b.x, game.LEFT, game.RIGHT),
                                           (b.y, game.TOP, game.PADDLE_TOP)):
                self.assertGreaterEqual(coordinate, low + game.RADIUS - 1e-6)
                self.assertLessEqual(coordinate, high - game.RADIUS + 1e-6)
            self.assertGreater(b.time, a.time)
            self.assertAlmostEqual(math.hypot(b.x - a.x, b.y - a.y),
                                   (b.time - a.time) * game.SPEED, places=5)
            for step in range(1, 101):
                x = a.x + (b.x - a.x) * step / 101
                y = a.y + (b.y - a.y) * step / 101
                for block in live:
                    overlaps_x = block.x - game.RADIUS < x < block.x + game.BRICK_W + game.RADIUS
                    overlaps_y = block.y - game.RADIUS < y < block.y + game.BRICK_H + game.RADIUS
                    self.assertFalse(overlaps_x and overlaps_y, (a, b, block))
            if b.event == 'brick':
                block = b.brick
                self.assertIn(block, live)
                dx = max(block.x - b.x, b.x - block.x - game.BRICK_W, 0)
                dy = max(block.y - b.y, b.y - block.y - game.BRICK_H, 0)
                self.assertAlmostEqual(max(dx, dy), game.RADIUS, places=6)
                after = frames[i + 1]
                if math.isclose(dx, game.RADIUS):
                    self.assertLessEqual((b.x - a.x) * (after.x - b.x), 0)
                if math.isclose(dy, game.RADIUS):
                    self.assertLessEqual((b.y - a.y) * (after.y - b.y), 0)
                live.remove(block)
            if b.event == 'paddle':
                paddle = game.paddle_center(b.x)
                self.assertLessEqual(abs(paddle - b.x), game.PADDLE_WIDTH / 2)
                self.assertAlmostEqual(b.y + game.RADIUS, game.PADDLE_TOP)
        self.assertFalse(live)

    def test_rejects_invalid_counts_without_overwriting_the_previous_artifact(self):
        for count in (-1, True, 1.7):
            with self.subTest(count=count), tempfile.TemporaryDirectory() as tmp:
                source, output = Path(tmp) / 'calendar.json', Path(tmp) / 'breakout.svg'
                source.write_text(json.dumps({'owner': 'fixture', 'as_of': '2025-03-11', 'days': [
                    {'date': '2025-03-05', 'count': count}]}), encoding='utf-8')
                output.write_bytes(b'previous snapshot')
                self.assertNotEqual(run_script('build_breakout.py', source, output).returncode, 0)
                self.assertEqual(output.read_bytes(), b'previous snapshot')


if __name__ == '__main__':
    unittest.main()
