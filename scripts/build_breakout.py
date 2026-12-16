"""Render a self-contained Breakout replay from the profile's contribution calendar."""
import argparse
from dataclasses import dataclass
from datetime import date, timedelta
import json
import math
from pathlib import Path
from tempfile import NamedTemporaryFile
import xml.etree.ElementTree as ET


WEEKS = 13
LEFT, RIGHT, TOP, PADDLE_TOP = 28, 708, 31, 216
BRICK_W, BRICK_H = 42, 9
PADDLE_WIDTH, RADIUS, SPEED = 66, 3.5, 182
EPSILON = 1e-8


@dataclass(frozen=True)
class Brick:
    day: date
    count: int
    x: int
    y: int


@dataclass(frozen=True)
class Frame:
    time: float
    x: float
    y: float
    event: str
    brick: Brick | None = None


def calendar_cells(calendar):
    until = date.fromisoformat(calendar['as_of'])
    start = until - timedelta(days=until.weekday(), weeks=WEEKS - 1)
    cells = {}
    for row in calendar['days']:
        day = date.fromisoformat(row['date'])
        count = row['count']
        if type(count) is not int or count < 0:
            raise ValueError(f'Cantidad de contribuciones no válida para {day}.')
        if start <= day <= until:
            if day in cells:
                raise ValueError(f'Día duplicado en el calendario: {day}.')
            week, weekday = divmod((day - start).days, 7)
            cells[day] = Brick(day, count, 47 + week * 50, 45 + weekday * 17)
    return start, until, [cells[day] for day in sorted(cells)]


def interval(position, velocity, low, high):
    if velocity == 0:
        return (-math.inf, math.inf) if low <= position <= high else (math.inf, -math.inf)
    a, b = (low - position) / velocity, (high - position) / velocity
    return min(a, b), max(a, b)


def brick_contact(x, y, vx, vy, brick):
    # A square arcade ball hits exactly when its center enters the expanded brick.
    x_in, x_out = interval(x, vx, brick.x - RADIUS, brick.x + BRICK_W + RADIUS)
    y_in, y_out = interval(y, vy, brick.y - RADIUS, brick.y + BRICK_H + RADIUS)
    entry = max(x_in, y_in)
    if entry <= EPSILON or entry > min(x_out, y_out) + EPSILON:
        return None
    return entry, abs(x_in - entry) < EPSILON, abs(y_in - entry) < EPSILON


def aim(x, y, bricks):
    # Choose a live target near a diagonal return. A nearer brick can intercept it.
    def priority(brick):
        dx = abs(brick.x + BRICK_W / 2 - x)
        dy = y - (brick.y + BRICK_H / 2)
        return abs(dx - dy), -brick.y, brick.day

    target = min(bricks, key=priority)
    dx, dy = target.x + BRICK_W / 2 - x, target.y + BRICK_H / 2 - y
    scale = SPEED / math.hypot(dx, dy)
    return dx * scale, dy * scale


def paddle_center(ball_x):
    return max(LEFT + PADDLE_WIDTH / 2, min(RIGHT - PADDLE_WIDTH / 2, ball_x))


def simulate(bricks):
    x, y = (LEFT + RIGHT) / 2, PADDLE_TOP - RADIUS
    frames = [Frame(0, x, y, 'paddle')]
    live = list(bricks)
    if not live:
        return frames
    vx, vy = aim(x, y, live)
    while True:
        # Each candidate carries the two reflection axes and an optional brick.
        vertical_limit = PADDLE_TOP - RADIUS if vy > 0 else TOP + RADIUS
        events = [((vertical_limit - y) / vy, False, True, None)]
        if vx:
            side = RIGHT - RADIUS if vx > 0 else LEFT + RADIUS
            events.append(((side - x) / vx, True, False, None))
        for brick in live:
            contact = brick_contact(x, y, vx, vy, brick)
            if contact is not None:
                events.append((*contact, brick))
        elapsed = min(event[0] for event in events)
        contacts = [event for event in events if abs(event[0] - elapsed) < EPSILON]
        x, y = x + elapsed * vx, y + elapsed * vy
        touched = next((brick for _, _, _, brick in contacts if brick is not None), None)
        at_paddle = vy > 0 and abs(y - (PADDLE_TOP - RADIUS)) < EPSILON
        kind = 'paddle' if at_paddle else 'brick' if touched else 'wall'
        frames.append(Frame(frames[-1].time + elapsed, x, y, kind, touched))
        if touched:
            live.remove(touched)
        if at_paddle:
            if not live:
                return frames
            vx, vy = aim(x, y, live)
        else:
            if any(hit_x for _, hit_x, _, _ in contacts):
                vx = -vx
            if any(hit_y for _, _, hit_y, _ in contacts):
                vy = -vy


COLORS = """
:root {
  --sky:#101421; --wall:#3b4b62; --mark:#283546; --ink:#d9e4f1; --soft:#a2b4c8;
  --l1:#507092; --l2:#657fb3; --l3:#8a82d0; --l4:#b4a3e6;
  --edge:#c7ddfa; --paddle:#797bc5; --ice:#b4ecff; --rim:#52779b;
}
@media (prefers-color-scheme:light) {
  :root {
    --sky:#f2f4fa; --wall:#aebccc; --mark:#d3dbe6; --ink:#293b52; --soft:#4f6379;
    --l1:#718baa; --l2:#637eaf; --l3:#776ab0; --l4:#785699;
    --edge:#eef5ff; --paddle:#5b60b3; --rim:#2b4d75;
  }
}
.field {fill:var(--sky)} .wall {fill:none;stroke:var(--wall);stroke-width:1.4}
.slot {fill:var(--mark)} .edge {stroke:var(--edge);stroke-opacity:.68}
text {font-family:Consolas,'Liberation Mono',monospace;fill:var(--soft);font-size:12px}
.date {font-size:14px;fill:var(--ink)} .weekday {font-size:10px}
.brick {animation-duration:var(--run);animation-iteration-count:infinite;animation-timing-function:steps(1,end)}
#ball {animation:ball-flight var(--run) linear infinite}
#paddle {animation:paddle-track var(--run) linear infinite}
.paddle-base {fill:var(--paddle)} .ice {fill:var(--ice)} .rim {fill:var(--rim)}
@media (prefers-reduced-motion:reduce) {
  .brick,#paddle,#ball {animation:none!important}
}
"""


def animation(frames):
    first, last = frames[0], frames[-1]
    # The ball docks after the last brick, then glides back with the paddle.
    dock = last.time + .25
    reset = dock + max(.7, abs(last.x - first.x) / SPEED)
    duration = reset + .45

    def percent(time):
        return f'{time / duration * 100:.7f}%'

    def track(name, positions):
        keys = ''.join(f'{percent(time)}{{transform:translate({x:.3f}px,{y:.3f}px)}}'
                       for time, x, y in positions)
        return f'@keyframes {name}{{{keys}}}'

    ball = [(f.time, f.x, f.y) for f in frames]
    ball.extend([(dock, last.x, last.y), (reset, first.x, first.y), (duration, first.x, first.y)])
    paddle = [(0, first.x, PADDLE_TOP)]
    prior = first
    for frame in frames[1:]:
        if frame.event == 'paddle':
            span = frame.time - prior.time
            paddle.extend([(prior.time + span * .18, paddle_center(prior.x), PADDLE_TOP),
                           (frame.time - span * .13, paddle_center(frame.x), PADDLE_TOP),
                           (frame.time, paddle_center(frame.x), PADDLE_TOP)])
            prior = frame
    paddle.extend([(dock, paddle_center(last.x), PADDLE_TOP),
                   (reset, first.x, PADDLE_TOP), (duration, first.x, PADDLE_TOP)])
    css = [f':root{{--run:{duration:.7f}s}}', track('ball-flight', ball), track('paddle-track', paddle)]
    for f in frames:
        if f.brick:
            key = f'hit-{f.brick.day.isoformat()}'
            css.append(f'@keyframes {key}{{from{{opacity:1}}{percent(f.time)},to{{opacity:0}}}}')
    return '\n'.join(css)


def render(calendar):
    start, until, cells = calendar_cells(calendar)
    bricks = [cell for cell in cells if cell.count > 0]
    frames = simulate(bricks)
    svg = ET.Element('svg', {'xmlns': 'http://www.w3.org/2000/svg', 'viewBox': '0 0 736 257',
                             'width': '736', 'height': '257', 'role': 'img',
                             'aria-labelledby': 'arcade-title arcade-desc'})
    ET.SubElement(svg, 'title', id='arcade-title').text = 'Breakout de contribuciones'
    ET.SubElement(svg, 'desc', id='arcade-desc').text = (
        f'Calendario de @{calendar["owner"]} del {start} al {until}. Las columnas son semanas y '
        'las filas van de lunes a domingo. Cada ladrillo es un día con actividad. '
        'El color indica la cantidad y la bola retira cada ladrillo al tocarlo.')
    ET.SubElement(svg, 'style').text = COLORS + (animation(frames) if bricks else '')
    ET.SubElement(svg, 'rect', {'class': 'field', 'width': '736', 'height': '257', 'rx': '9',
                               'fill': '#101421'})
    ET.SubElement(svg, 'text', {'class': 'date', 'x': '28', 'y': '20'}).text = f'{start} — {until}'
    ET.SubElement(svg, 'text', {'x': '708', 'y': '20', 'text-anchor': 'end'}).text = '13 SEMANAS'
    ET.SubElement(svg, 'path', {'class': 'wall', 'd': f'M{LEFT} {PADDLE_TOP + 7}V{TOP}H{RIGHT}V{PADDLE_TOP + 7}'})
    for i, letter in enumerate('LMXJVSD'):
        ET.SubElement(svg, 'text', {'class': 'weekday', 'x': '15', 'y': str(53 + 17 * i),
                                   'text-anchor': 'middle'}).text = letter

    for cell in cells:
        day = cell.day.isoformat()
        if cell.count == 0:
            ET.SubElement(svg, 'rect', {'class': 'slot', 'data-date': day, 'x': str(cell.x + 19),
                                       'y': str(cell.y + 4), 'width': '4', 'height': '2'})
            continue
        level = 1 + (cell.count >= 2) + (cell.count >= 5) + (cell.count >= 10)
        brick = ET.SubElement(svg, 'g', {'class': 'brick', 'data-date': day,
                              'data-count': str(cell.count), 'style': f'animation-name:hit-{day}'})
        unit = 'contribución' if cell.count == 1 else 'contribuciones'
        ET.SubElement(brick, 'title').text = f'{day} · {cell.count} {unit}'
        ET.SubElement(brick, 'rect', {'x': str(cell.x), 'y': str(cell.y), 'width': str(BRICK_W),
                      'height': str(BRICK_H), 'rx': '1', 'fill': f'var(--l{level})'})
        ET.SubElement(brick, 'path', {'class': 'edge', 'd': f'M{cell.x + 2} {cell.y + 1.5}h{BRICK_W - 4}'})
    if not bricks:
        message = 'Sin actividad en los días disponibles' if cells else 'Sin datos en este período'
        ET.SubElement(svg, 'text', {'id': 'empty-window', 'x': '368', 'y': '177',
                                    'text-anchor': 'middle'}).text = message

    start_x = frames[0].x
    paddle = ET.SubElement(svg, 'g', id='paddle', transform=f'translate({start_x:g} {PADDLE_TOP})')
    half = PADDLE_WIDTH // 2
    ET.SubElement(paddle, 'path', {'class': 'paddle-base',
                  'd': f'M{-half + 3} 0H{half - 3}l3 3v3h{-PADDLE_WIDTH}V3Z'})
    ET.SubElement(paddle, 'rect', {'class': 'ice', 'x': str(-half + 5), 'y': '0',
                                  'width': str(PADDLE_WIDTH - 10), 'height': '2'})
    # Static presentation attributes show a complete board when animation is disabled.
    ball = ET.SubElement(svg, 'g', id='ball', transform=f'translate({start_x:g} {PADDLE_TOP - 25})')
    ET.SubElement(ball, 'rect', {'class': 'rim', 'x': '-3.5', 'y': '-3.5', 'width': '7', 'height': '7'})
    ET.SubElement(ball, 'rect', {'class': 'ice', 'x': '-2.5', 'y': '-2.5', 'width': '5', 'height': '5'})
    ET.SubElement(svg, 'text', {'x': '28', 'y': '245'}).text = 'Un ladrillo por día con actividad'
    ET.SubElement(svg, 'text', {'x': '590', 'y': '245', 'text-anchor': 'end'}).text = 'Menos'
    for level in range(1, 5):
        ET.SubElement(svg, 'rect', {'x': str(583 + 14 * level), 'y': '236', 'width': '10',
                                   'height': '9', 'rx': '1', 'fill': f'var(--l{level})'})
    ET.SubElement(svg, 'text', {'x': '657', 'y': '245'}).text = 'Más'
    ET.indent(svg)
    return ET.tostring(svg, encoding='utf-8') + b'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('calendar', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.calendar.resolve() == args.output.resolve():
        parser.error('El destino debe ser distinto del calendario.')
    data = render(json.loads(args.calendar.read_text(encoding='utf-8')))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    staged = NamedTemporaryFile(dir=args.output.parent, delete=False)
    temporary = Path(staged.name)
    try:
        with staged:
            staged.write(data)
        temporary.replace(args.output)
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
