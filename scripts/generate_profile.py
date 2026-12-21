#!/usr/bin/env python3
"""Generate the personalized header and upstream contribution grid."""
import argparse
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "2d83ce7ad5012924e1bae69cd197ebeba93d075c"


def header(user, glyph):
    # The pixel glyph rasterizer comes from github-readme-svg's terminal style.
    logo = "\n".join(
        f'<rect x="{39+c*10}" y="{66+r*10}" width="8" height="8" rx="1" fill="#bdbdbd"/>'
        for r, c in glyph(user[0])
    )
    name = html.escape(user)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="236" viewBox="0 0 900 236" role="img" aria-labelledby="title description">
  <title id="title">{name} / Java backend developer</title>
  <desc id="description">Monochrome terminal with a pixel-art initial and developer profile.</desc>
  <style>
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace; }}
    .entry {{ animation: appear .5s ease-out both; }}
    .cursor {{ animation: blink 1.2s steps(1) infinite; }}
    @keyframes appear {{ from {{ opacity: .35; }} to {{ opacity: 1; }} }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @media(prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <rect x=".5" y=".5" width="899" height="235" rx="8" fill="#101010" stroke="#363636"/>
  <rect x="1" y="1" width="898" height="34" rx="7" fill="#202020"/>
  <path d="M1 35.5H899" stroke="#363636"/>
  <circle cx="18" cy="18" r="3.5" fill="#777777"/>
  <circle cx="31" cy="18" r="3.5" fill="#555555"/>
  <circle cx="44" cy="18" r="3.5" fill="#363636"/>
  <text x="64" y="22" font-size="12" fill="#b3b3b3">maxainnn / profile</text>
  <text x="876" y="22" text-anchor="end" font-size="12" fill="#a0a0a0">~/github</text>
  <g class="entry">
    {logo}
    <path d="M158 57V204" stroke="#303030"/>
    <text x="184" y="70" font-size="14" fill="#a0a0a0">$ whoami</text>
    <text x="180" y="111" font-size="36" font-weight="700" letter-spacing="-1" fill="#eee">{name}</text>
    <text x="184" y="137" font-size="16" fill="#e0e0e0">Java backend developer</text>
    <text x="184" y="164" font-size="13" fill="#a3a3a3">Distributed systems / AI-assisted development</text>
    <text x="184" y="191" font-size="13" fill="#bdbdbd">Java · Spring · PostgreSQL · Kafka</text>
  </g>
  <text x="184" y="216" font-size="13" fill="#a0a0a0">$</text>
  <rect class="cursor" x="199" y="205" width="8" height="14" fill="#bdbdbd"/>
</svg>'''


def generate_grid(contrib, calendar):
    contrib.PALETTES["monochrome"] = (
        "#101010", "#242424", ["#494949", "#777777", "#ababab", "#e0e0e0"]
    )
    # Keep upstream statistics accurate and readable even without SVG animation.
    def static_count(x, y, value, cls, cycle, start, dur, suffix="", anchor="start", frames=24):
        return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{contrib.fmt(value)}{contrib.esc(suffix)}</text>'
    contrib.count_up = static_count
    svg = contrib.build_grid(calendar, "monochrome")
    # Neutralize default blue-grey GitHub colors; keep all marks monochrome.
    for old, new in {
        "#e6edf3": "#e0e0e0", "#8b949e": "#b3b3b3", "#6e7681": "#999999"
    }.items():
        svg = svg.replace(old, new)
    # Use a single intro animation; do not make the calendar disappear periodically.
    svg = svg.replace("infinite both; transform-box", "both; transform-box")
    svg = svg.replace("92%, 100% { transform: scale(0); opacity: 0; }",
                      "92%, 100% { transform: scale(1); opacity: 1; }")
    svg = svg.replace("keep it going!", "consecutive days").replace("start today", "consecutive days")
    # Give the subtitle breathing room after the upstream username title.
    svg = re.sub(r'(<text x=")([0-9.]+)(" y="36" class="sub">)',
                 lambda m: f"{m[1]}{float(m[2])+20:.1f}{m[3]}", svg)
    # Add a neutral outline matching the header.
    svg = svg.replace("</svg>", '<rect x=".5" y=".5" width="899" height="299" rx="14" fill="none" stroke="#363636"/>\n</svg>')
    return svg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True, help="Checkout of github-readme-svg at the pinned revision")
    parser.add_argument("--user", default="MaxainNN")
    parser.add_argument("--contrib-html", help="Optional saved GitHub contribution page")
    a = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", a.user):
        parser.error("invalid GitHub username")
    sys.path.insert(0, str(a.upstream.resolve()))
    import contrib
    from spectacle import _pixel_glyph
    calendar = contrib.load(a.user, a.contrib_html)
    if len(calendar.days) < 360:
        raise SystemExit("Incomplete contribution calendar; existing SVGs unchanged")
    outputs = {"terminal.svg": header(a.user, _pixel_glyph),
               "contrib-grid.svg": generate_grid(contrib, calendar)}
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    for filename, svg in outputs.items():
        (assets / filename).write_text(svg, encoding="utf-8")
    print(f"Generated assets for @{a.user} from {len(calendar.days)} days; {calendar.total} contributions")


if __name__ == "__main__":
    main()
