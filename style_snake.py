#!/usr/bin/env python3
"""Give the generated contribution snake a polished CODLYTIC gold-and-navy gradient skin."""
from pathlib import Path
import re
import sys

DEFS = """
<defs>
  <linearGradient id="pythonBody" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#FFE18A"/>
    <stop offset=".38" stop-color="#F5A623"/>
    <stop offset=".72" stop-color="#C58A25"/>
    <stop offset="1" stop-color="#9A6B18"/>
  </linearGradient>
  <linearGradient id="pythonHead" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#FFF8E8"/>
    <stop offset=".38" stop-color="#F5B942"/>
    <stop offset=".72" stop-color="#C58A25"/>
    <stop offset="1" stop-color="#FFE18A"/>
  </linearGradient>
  <pattern id="pythonScales" width="8" height="7" patternUnits="userSpaceOnUse">
    <rect width="8" height="7" fill="url(#pythonBody)"/>
    <path d="M0 2 Q2 0 4 2 Q6 4 8 2 M-4 5 Q-2 3 0 5 Q2 7 4 5 Q6 3 8 5" fill="none" stroke="#FFF8E8" stroke-opacity=".58" stroke-width=".8"/>
    <path d="M0 2 Q2 4 4 2" fill="none" stroke="#6B4A13" stroke-opacity=".38" stroke-width=".6"/>
  </pattern>
  <filter id="pythonShadow" x="-55%" y="-55%" width="210%" height="210%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="1.8" result="blur"/>
    <feFlood flood-color="#F5B942" flood-opacity=".48" result="glow"/>
    <feComposite in="glow" in2="blur" operator="in" result="softGlow"/>
    <feOffset dy="1" in="blur" result="offset"/>
    <feComponentTransfer in="offset" result="shadow"><feFuncA type="linear" slope=".42"/></feComponentTransfer>
    <feMerge><feMergeNode in="softGlow"/><feMergeNode in="shadow"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<style>
  .s { fill: url(#pythonScales) !important; stroke: #9A6B18; stroke-width: 1.05px; filter: url(#pythonShadow); }
  rect.s { rx: 5px; ry: 5px; }
  .snake-head { fill: url(#pythonHead); stroke: #FFE18A; stroke-width: 1px; filter: url(#pythonShadow); }
  .snake-scales { fill: url(#pythonScales); opacity: .94; }
  .snake-eye { fill: #F8FAFC; stroke: #6B4A13; stroke-width: .7px; }
  .snake-pupil { fill: #080F20; }
  .snake-nostril { fill: #FFF8E8; }
  .snake-tongue { fill: none; stroke: #FFE18A; stroke-width: 1.5px; stroke-linecap: round; stroke-linejoin: round; }
</style>
"""

HEAD = """
<g class="s s0">
  <path class="snake-head" d="M1 4 C2 0 7 -1 11 1 C15 3 16 7 14 11 C12 15 6 16 3 13 C0 11 -1 7 1 4 Z"/>
  <path class="snake-scales" d="M1 4 C2 0 7 -1 11 1 C15 3 16 7 14 11 C12 15 6 16 3 13 C0 11 -1 7 1 4 Z"/>
  <ellipse class="snake-eye" cx="10.8" cy="4.2" rx="1.65" ry="1.35"/>
  <ellipse class="snake-eye" cx="10.8" cy="10.1" rx="1.65" ry="1.35"/>
  <circle class="snake-pupil" cx="11.1" cy="4.2" r=".65"/>
  <circle class="snake-pupil" cx="11.1" cy="10.1" r=".65"/>
  <circle class="snake-nostril" cx="14.2" cy="7.2" r=".55"/>
  <path class="snake-tongue" d="M14.5 8 L17 8 M17 8 L18.4 6.8 M17 8 L18.4 9.2"/>
</g>
"""

def style(path: Path) -> None:
    svg = path.read_text(encoding="utf-8")
    # A premium navy panel with restrained gold detailing and a clear title strip.
    if 'id="codlyticSnakeCard"' not in svg:
        svg = re.sub(
            r'(<svg\b[^>]*>)',
            r'\1<defs><linearGradient id="snakeCardBg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#101D35"/><stop offset=".55" stop-color="#080F20"/><stop offset="1" stop-color="#111A2D"/></linearGradient><radialGradient id="snakeNebula"><stop offset="0" stop-color="#315078" stop-opacity=".32"/><stop offset="1" stop-color="#315078" stop-opacity="0"/></radialGradient><linearGradient id="snakeGoldLine"><stop stop-color="#9A6B18"/><stop offset=".5" stop-color="#FFE18A"/><stop offset="1" stop-color="#9A6B18"/></linearGradient></defs><rect id="codlyticSnakeCard" x="-16" y="-32" width="880" height="192" rx="16" fill="url(#snakeCardBg)" stroke="#806020" stroke-width="1.5"/><ellipse cx="190" cy="65" rx="210" ry="105" fill="url(#snakeNebula)"/><ellipse cx="690" cy="105" rx="190" ry="95" fill="url(#snakeNebula)"/><g id="codlyticStars" fill="#FFE8A6"><circle cx="58" cy="18" r="1.1" opacity=".65"/><circle cx="136" cy="117" r=".8" opacity=".5"/><circle cx="248" cy="12" r=".9" opacity=".55"/><circle cx="334" cy="138" r="1" opacity=".5"/><circle cx="478" cy="15" r=".8" opacity=".6"/><circle cx="592" cy="128" r="1.1" opacity=".45"/><circle cx="728" cy="26" r=".9" opacity=".55"/><circle cx="808" cy="116" r="1" opacity=".55"/><path d="M405 22v5m-2.5-2.5h5M770 75v4m-2-2h4" stroke="#FFE8A6" stroke-width=".65" opacity=".42"/></g>',
            svg,
            count=1,
        )
    if 'id="pythonScales"' in svg:
        svg = re.sub(r"<defs>.*?</defs>\\s*<style>.*?</style>", DEFS.strip(), svg, count=1, flags=re.S)
    else:
        svg = svg.replace(">", ">" + DEFS, 1)
        svg, count = re.subn(r'<rect class="s s0"[^>]*/>', HEAD, svg, count=1)
        if count != 1:
            raise SystemExit(f"Could not find moving snake head in {path}")
    # Draw the title and small glints last so they sit above the animated grid.
    if 'id="codlyticSnakeHeader"' not in svg:
        header = '''
<g id="codlyticSnakeHeader" font-family="Segoe UI, Arial, sans-serif">
  <path d="M0 -25 H848" stroke="url(#snakeGoldLine)" stroke-opacity=".65" stroke-width="1"/>
  <circle cx="14" cy="-14" r="2.4" fill="#FFE18A"/>
  <text x="24" y="-10" fill="#FFE18A" font-size="10" font-weight="700" letter-spacing="2.1">CODLYTIC  /  CONTRIBUTION TRAIL</text>
  <text x="846" y="-10" fill="#B9C4D8" font-size="8" text-anchor="end" letter-spacing="1.1">KEEP BUILDING</text>
  <path d="M12 151 H852" stroke="#9A6B18" stroke-opacity=".35" stroke-width=".8"/>
  <circle cx="852" cy="151" r="2" fill="#F5B942"/>
</g>'''
        svg = svg.replace("</svg>", header + "\n</svg>")
    path.write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    for name in sys.argv[1:]:
        style(Path(name))
