"""Genera las fichas de proyectos y tecnologías sin red ni paquetes externos.

Ejecutar con ``python scripts/build_portfolio.py``. Los nombres, grupos y textos
se editan aquí. portfolio-icons contiene los trazados de Devicon y su licencia.
"""

from html import escape
import json
from math import exp, sin, tau
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "eclipse"
ICON_DIR = Path(__file__).resolve().parent / "portfolio-icons"

CHARCOAL = "#0B0D12"
SILVER = "#EDF0F6"
BODY = "#BDC6D4"
ICE = "#A2CAED"
VIOLET = "#B2A6F5"
SERIF = "Georgia, 'Times New Roman', serif"
SANS = "'Segoe UI', Arial, sans-serif"
MONO = "Consolas, 'Liberation Mono', monospace"

# Los nombres identifican herramientas personales. Las fichas de proyectos
# declaran por separado las tecnologías de cada repositorio.
GROUPS = (
    ("Interfaz", (
        ("React", "react-original"), ("TypeScript", "typescript-plain"),
        ("JavaScript", "javascript-plain"), ("Vite", "vitejs-plain"),
        ("Tailwind CSS", "tailwindcss-original"),
    )),
    ("Backend", (
        ("Node.js", "nodejs-plain"), ("NestJS", "nestjs-original"),
        ("FastAPI", "fastapi-plain"), ("Spring Boot", "spring-original"),
        ("Java", "java-plain"), ("Python", "python-plain"),
    )),
    ("Datos", (
        ("PostgreSQL", "postgresql-plain"), ("MySQL", "mysql-original"),
        ("MongoDB", "mongodb-plain"), ("SQLite", "sqlite-plain"),
        ("Prisma", "prisma-original"), ("SQL Server", "microsoftsqlserver-plain"),
    )),
    ("Herramientas y pruebas", (
        ("Docker", "docker-plain"), ("Git", "git-plain"),
        ("GitHub Actions", "githubactions-plain"), ("Maven", "maven-plain"),
        ("Jest", "jest-plain"), ("Storybook", "storybook-plain"),
    )),
    ("Plataformas y hardware", (
        (".NET", "dotnetcore-plain"), ("Tomcat", "tomcat-line"),
        ("Linux", "linux-plain"), ("Arduino / ESP32", "arduino-plain"),
    )),
)


def label(x, y, value, size, color, font=SANS, spacing=None):
    tracking = f' letter-spacing="{spacing}"' if spacing is not None else ""
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="{font}" '
            f'font-size="{size}"{tracking}>{escape(value)}</text>')


def document(width, height, title, description, elements):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc" lang="es">',
        f'<title id="title">{escape(title)}</title>',
        f'<desc id="desc">{escape(description)}</desc>',
        *elements,
        '</svg>\n',
    ])


def wave_engraving():
    """Trazas originales que evocan un oscilograma, sin datos de participantes."""
    lines = [
        '<defs><linearGradient id="ink" x1="0%" x2="100%">'
        '<stop stop-color="#7794B6"/><stop offset=".46" stop-color="#C6DBEF"/>'
        '<stop offset="1" stop-color="#8FAFCE"/></linearGradient></defs>',
        '<g fill="none" stroke="url(#ink)" stroke-linecap="round" stroke-linejoin="round">',
    ]
    for row in range(15):
        depth = row / 14
        points = []
        for step in range(49):
            t = step / 48
            # Cada línea varía de fase al atravesar los dos pliegues centrales.
            y = (48 + 2.18 * row + 1.9 * sin(tau * (1.66 * t - .14 * depth))
                 - (13.7 + 3.4 * depth) * exp(-((t - .37 - .04 * depth) / .087) ** 2)
                 + (15.7 + 4 * depth) * exp(-((t - .60 + .025 * depth) / .074) ** 2)
                 - 3.8 * exp(-((t - .85 + .02 * depth) / .067) ** 2))
            points.append(f'{277 + 78 * t:.2f},{y:.2f}')
        stroke = .85 if row % 4 == 0 else .66
        lines.append(f'<polyline points="{" ".join(points)}" stroke-width="{stroke}"/>')
    return "\n".join([*lines, '</g>'])


def hotel_key():
    """Llave de hotel dibujada con arco oval, vástago biselado y dos dientes."""
    return '''<g transform="translate(315 48) rotate(-34)" fill="none" stroke-linejoin="round">
  <g stroke="#B5ADEF" stroke-width="1.3">
    <path d="M-3.4 13.1V67.4Q-3.4 68.5-2.2 68.5H7.9V62.1H2.8V58.2H8.8V52.1H2.8V48.6H6.2V44.2H2.8V13.1"/>
    <ellipse rx="17.9" ry="13.4"/>
    <ellipse rx="14.8" ry="10.6"/>
  </g>
  <ellipse rx="11.9" ry="8.1" stroke="#C9C2E8" stroke-width=".9"/>
  <path d="M-1.2 15.6V64.6M-3.1 22.6H2.4M-3.1 24.5H2.4M3.9 54.3H6.6M3.6 64.1H5.8" stroke="#938EBE" stroke-width=".9"/>
  <path d="M-12.4-4.2C-10.5-7.6-6-9.6-.8-9.8" stroke="#E0DAF6" stroke-width=".7" stroke-linecap="round"/>
</g>'''


def project_card(title, description, lines, stack, accent, illustration):
    return document(374, 152, title, description, [
        '<defs><linearGradient id="panel" x2="1" y2=".68" gradientUnits="objectBoundingBox">'
        '<stop stop-color="#10141E"/><stop offset="1" stop-color="#151827"/>'
        '</linearGradient></defs>',
        '<rect x=".5" y=".5" width="373" height="151" rx="9" fill="url(#panel)" stroke="#33394A"/>',
        f'<path d="M18 17.5h23" stroke="{accent}" stroke-width="1.7"/>',
        label(17.5, 58, title, 34, SILVER, SERIF, "-.6"),
        label(18, 84, lines[0], 15, BODY),
        label(18, 105, lines[1], 15, BODY),
        label(18, 134, stack, 13.4, accent, MONO),
        illustration,
    ])


def inventory(icons, license_text, mobile=False):
    # En móvil, la última columna pasa a una fila nueva mediante un segundo SVG.
    columns = (16, 177) if mobile else (16, 145, 272)
    width = 330 if mobile else 408
    row_step = 29 if mobile else 25
    group_gap = 24 if mobile else 22
    section_y = 72
    icon_size = 20
    scale = icon_size / icons['units_per_em']
    # La fuente SVG mide hacia arriba desde su línea base.
    ascent = icons['ascent'] * scale
    tints = (ICE, '#B5B7E5', '#A2B9D7', '#B8B0E3', '#B5C9DE', '#9FB8D8')
    content = [label(16, 41, 'Tecnologías', 34, SILVER, SERIF, '-.6')]
    description = []
    for group, entries in GROUPS:
        content.append(label(16, section_y, group.upper(), 12, '#ABBBD0', MONO, '1.15'))
        description.append(f'{group}: {", ".join(name for name, _ in entries)}.')
        for index, (name, glyph) in enumerate(entries):
            row, column = divmod(index, len(columns))
            x = columns[column]
            baseline = section_y + 27 + row * row_step
            translate_y = baseline - 16 + ascent
            path = icons['paths'][glyph]
            content.append(
                f'<path fill="{tints[index % len(tints)]}" '
                f'transform="translate({x} {translate_y:g}) scale({scale:g} {-scale:g})" d="{path}"/>'
            )
            content.append(label(x + 26, baseline, name, 15, '#E0E5EF'))
        section_y = baseline + group_gap

    height = baseline + 20
    credit = (f"{icons['credit']} · {icons['version']} · {icons['source']}\n"
              "Selección y recoloración de 27 glifos. Las marcas pertenecen a sus titulares. "
              "Spring identifica Spring Boot y Arduino identifica la pareja Arduino / ESP32.\n"
              + license_text)
    return document(width, height, 'Tecnologías', ' '.join(description), [
        f'<metadata>{escape(credit)}</metadata>',
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="9" '
        f'fill="{CHARCOAL}" stroke="#232A35"/>',
        *content,
    ])


def main():
    icons = json.loads((ICON_DIR / 'devicon-paths.json').read_text(encoding='utf-8'))
    license_text = (ICON_DIR / 'LICENSE.txt').read_text(encoding='utf-8').strip()
    cards = {
        'neurosync.svg': project_card(
            'NeuroSync Care',
            'Laboratorio universitario de biofeedback EEG en tareas cognitivas. '
            'Proyecto experimental sin uso clínico. FastAPI, React y TypeScript.',
            ('Biofeedback EEG en tareas cognitivas.', 'Laboratorio universitario experimental.'),
            'FastAPI · React · TypeScript', ICE, wave_engraving(),
        ),
        'staybill.svg': project_card(
            'StayBill',
            'Aplicación de escritorio para gestionar habitaciones y facturación hotelera. '
            'Desarrollada con Java Swing, Maven y MySQL.',
            ('Gestión de habitaciones y facturación', 'hotelera desde el escritorio.'),
            'Java Swing · Maven · MySQL', VIOLET, hotel_key(),
        ),
        'tecnologias.svg': inventory(icons, license_text),
        'tecnologias-mobile.svg': inventory(icons, license_text, mobile=True),
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for filename, artwork in cards.items():
        (OUTPUT / filename).write_text(artwork, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
