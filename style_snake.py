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
    # Match the rounded navy-and-gold cards used by Trophy Cabinet and GitHub Signal.
    if 'id="codlyticSnakeCard"' not in svg:
        svg = re.sub(
            r'(<svg\\b[^>]*>)',
            r'\\1<rect id="codlyticSnakeCard" x="-16" y="-32" width="880" height="192" rx="16" fill="#080F20" stroke="#806020" stroke-width="1.5"/><path d="M0 -31 H848" stroke="#F5B942" stroke-width="2"/>',
            svg,
            count=1,
        )
    if 'id="pythonScales"' in svg:
        svg = re.sub(r"<defs>.*?</defs>\\s*<style>.*?</style>", DEFS.strip(), svg, count=1, flags=re.S)
        path.write_text(svg, encoding="utf-8")
        return
    svg = svg.replace(">", ">" + DEFS, 1)
    svg, count = re.subn(r'<rect class="s s0"[^>]*/>', HEAD, svg, count=1)
    if count != 1:
        raise SystemExit(f"Could not find moving snake head in {path}")
    path.write_text(svg, encoding="utf-8")

if __name__ == "__main__":
    for name in sys.argv[1:]:
        style(Path(name))
