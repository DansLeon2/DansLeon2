"""Apply the Eclipse palette to a native Platane SVG, keeping its paths and timing."""
import argparse
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
import xml.etree.ElementTree as ET


SVG = '{http://www.w3.org/2000/svg}'
ET.register_namespace('', SVG[1:-1])

PALETTE = """
:root {
  --sky:#101421; --cb:#2d394d; --ce:#182131; --c0:#182131;
  --c1:#34475c; --c2:#455d74; --c3:#586f86; --c4:#70899d;
  --cs:#8584ee; --neck:#737de4; --tail:#a38bee;
  --ice:#b4ecff; --rim:#395e84; --eye:#101d35;
}
@media (prefers-color-scheme:light) {
  :root {
    --sky:#f2f4fa; --cb:#c9d2df; --ce:#e5eaf2; --c0:#e5eaf2;
    --c1:#bbc8d6; --c2:#9eafc1; --c3:#8299af; --c4:#69839b;
    --cs:#7760cb; --neck:#5964c3; --tail:#8c68cf; --rim:#294c78;
  }
}
#eclipse-field {fill:var(--sky)}
.s.s1 {fill:var(--neck)}
.s.s3 {fill:var(--tail)}
.s {stroke:var(--rim);stroke-width:.7}
#snake-face {fill:var(--ice);stroke:var(--rim);stroke-width:1.4}
#snake-eye {fill:var(--eye);stroke:none}
@media (prefers-reduced-motion:reduce) {
  .c,.s,.u {animation:none!important}
}
"""


def style(source: Path, destination: Path | None = None) -> None:
    """The one-argument form keeps the original workflow's native sibling backup."""
    tree = ET.parse(source)
    root = tree.getroot()
    native_style = root.find(SVG + 'style')
    head = root.find(f"{SVG}rect[@class='s s0']")
    if head is None or native_style is None or '--cb:' not in (native_style.text or ''):
        raise ValueError('SVG de Platane no reconocido.')

    x, y, width, height = root.attrib['viewBox'].split()
    field = ET.Element(SVG + 'rect', {'id': 'eclipse-field', 'x': x, 'y': y,
                       'width': width, 'height': height, 'rx': '9', 'fill': '#101421'})
    root.insert(0, field)
    title = ET.Element(SVG + 'title', {'id': 'snake-title'})
    title.text = 'Snake de contribuciones de GitHub'
    root.insert(0, title)
    root.set('role', 'img')
    root.set('aria-labelledby', 'snake-title')

    # The native s0 keyframes translate the whole group, including its pixel eye.
    root.remove(head)
    group = ET.SubElement(root, SVG + 'g', {'class': head.attrib.pop('class'), 'id': 'snake-head'})
    group.append(head)
    head.set('id', 'snake-face')
    head.set('rx', '3.2')
    head.set('ry', '3.2')
    for axis in ('x', 'y', 'width', 'height'):
        if axis not in head.attrib:
            raise ValueError('Falta la geometría de la cabeza de Snake.')
    eye_x = float(head.get('x')) + float(head.get('width')) * .23
    eye_y = float(head.get('y')) + float(head.get('height')) * .21
    eye_size = min(float(head.get('width')), float(head.get('height'))) * .30
    ET.SubElement(group, SVG + 'rect', {
        'id': 'snake-eye', 'x': f'{eye_x:.2f}', 'y': f'{eye_y:.2f}',
        'width': f'{eye_size:.2f}', 'height': f'{eye_size:.2f}', 'rx': '.6',
    })
    ET.SubElement(root, SVG + 'style').text = PALETTE

    if destination is None:
        native = source.with_name('github-snake-platane.svg')
        if source == native:
            destination = source.with_name('github-snake.svg')
        else:
            shutil.copyfile(source, native)
            destination = source
    elif source.resolve() == destination.resolve():
        raise ValueError('El destino debe ser distinto del SVG nativo.')

    destination.parent.mkdir(parents=True, exist_ok=True)
    staged = NamedTemporaryFile(dir=destination.parent, delete=False)
    temporary = Path(staged.name)
    try:
        with staged:
            tree.write(staged, encoding='utf-8')
            staged.write(b'\n')
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', nargs='?', type=Path)
    args = parser.parse_args()
    style(args.source, args.destination)
