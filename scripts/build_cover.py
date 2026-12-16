"""Build the profile cover from one fixed illustration and editable SVG layers."""

import argparse
from base64 import b64encode
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art" / "eclipse" / "paisaje.jpg"
OUT = ROOT / "assets" / "eclipse"

# Coordinates refer to the 1200 × 400 landscape, along the luminous accretion disk.
# Each tuple is x, y, travel path, phase in seconds, opacity and streak length.
FILAMENTS = (
    (693, 135, "M0 0 Q4 -1 10 -4", -2.3, .70, 2.6),
    (798, 87, "M0 0 Q5 -4 10 -7", -7.1, .77, 2.9),
    (856, 57, "M0 0 Q5 -2 12 -3", -4.0, .62, 3.8),
    (984, 66, "M0 0 Q4 2 8 5", -10.5, .82, 2.5),
    (1052, 217, "M0 0 Q-4 3 -11 6", -8.8, .78, 3.1),
    (1008, 243, "M0 0 Q-6 2 -13 3", -.6, .72, 3.4),
)


def dust():
    pieces = ['<g id="polvo" fill="#eff5ff" stroke="#cfdbff" stroke-linecap="round">']
    for x, y, route, phase, alpha, length in FILAMENTS:
        pieces.append(f'''<g transform="translate({x} {y})"><g opacity="0">
          <path d="M{-length} 1.2 Q-1 .5 0 0" stroke-width=".7" fill="none"/>
          <circle r=".95" stroke="none"/>
          <animateMotion path="{route}" begin="{phase}s" dur="12s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0;0;{alpha};{alpha * .8:.2f};0;0"
              keyTimes="0;.09;.35;.58;.83;1" begin="{phase}s" dur="12s" repeatCount="indefinite"/>
        </g></g>''')
    pieces.append("</g>")
    return "".join(pieces)


def cover(photo, mobile, moving):
    width, height = (390, 305) if mobile else (1200, 400)
    scene_transform = "translate(-205 105) scale(.5)" if mobile else "translate(0)"
    if mobile:
        words = '''<text class="tag" x="19" y="33" font-size="11" letter-spacing="2">@DANSLEON2</text>
          <text class="name" x="17" y="83" font-size="44">Leon D. Anny</text>
          <text class="role" x="19" y="113" font-size="16">Estudiante de Ingeniería en Software</text>
          <path d="M20 137h20" stroke="#a2caed"/><text class="place" x="48" y="141" font-size="12">Cuenca, Ecuador</text>'''
        veil = '<rect y="104" width="390" height="59" fill="url(#velo)"/>'
    else:
        words = '''<text class="tag" x="46" y="77" font-size="15" letter-spacing="2.6">@DANSLEON2</text>
          <text class="name" x="42" y="177" font-size="82">Leon D. Anny</text>
          <text class="role" x="47" y="224" font-size="26">Estudiante de Ingeniería en Software</text>
          <path d="M49 302h36" stroke="#a2caed" stroke-width="2"/><text class="place" x="96" y="308" font-size="19">Cuenca, Ecuador</text>'''
        veil = ""
    motion = dust() if moving else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
      width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="titulo descripcion">
      <title id="titulo">Leon D. Anny · Ingeniería en Software</title>
      <desc id="descripcion">Cuenca, Ecuador. En una cresta, un sombrero de paja y una pequeña bandera pirata descansan frente al eclipse.</desc>
      <defs><linearGradient id="velo" x2="0" y2="1" gradientUnits="objectBoundingBox">
        <stop stop-color="#000"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient></defs>
      <style>.name{{fill:#f1f0ee;font-family:Georgia,'Times New Roman',serif}}.role{{fill:#f1f0ee;font-family:'Segoe UI',Arial,sans-serif}}
        .tag,.place{{font-family:Consolas,'Liberation Mono',monospace}}.tag{{fill:#a2caed}}.place{{fill:#c3cdda}}
        @media(prefers-reduced-motion:reduce){{#polvo{{display:none}}}}</style>
      <rect width="100%" height="100%" fill="#000"/>
      <g transform="{scene_transform}"><image width="1200" height="400" preserveAspectRatio="none" xlink:href="{photo}"/>{motion}</g>
      {veil}{words}
    </svg>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--still-only", action="store_true", help="Build only the motion-free covers.")
    args = parser.parse_args()
    photo = "data:image/jpeg;base64," + b64encode(ART.read_bytes()).decode("ascii")
    OUT.mkdir(parents=True, exist_ok=True)
    for mobile, stem in ((False, "portada"), (True, "portada-movil")):
        for moving in ((False,) if args.still_only else (False, True)):
            filename = stem + ("" if moving else "-quieta") + ".svg"
            (OUT / filename).write_text(cover(photo, mobile, moving), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
