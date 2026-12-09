#!/usr/bin/env python3
"""Add an animated Matrix code-rain backdrop behind generated contribution cells."""

from pathlib import Path
import re
import sys
import zlib

dist = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
glyphs = "アイウエオカキクケコサシスセソタチツテトナニヌネノ0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
style_addition = """
    @keyframes matrixDigitalRain {
      0% { transform: translateY(-10px); opacity: 0; }
      18% { opacity: 0.62; }
      82% { opacity: 0.42; }
      100% { transform: translateY(12px); opacity: 0; }
    }
    .matrix-code-rain text {
      font-family: monospace;
      font-size: 11px;
      fill: #16ff4d;
      opacity: 0.82;
      animation: matrixDigitalRain 2.4s linear infinite;
    }
    .matrix-code-rain text.rain-head {
      fill: #c1ffce;
      opacity: 0.96;
      font-weight: bold;
    }
    rect.cell.rain-loop { fill-opacity: 0.30; }\n    rect.cell.lock-1, rect.cell.lock-2, rect.cell.lock-3, rect.cell.lock-4 { fill-opacity: 0.92; }
"""

files = sorted(dist.glob("matrix-rain*.svg"))
if not files:
    raise SystemExit("No generated Matrix SVGs found in dist/")

for path in files:
    svg = path.read_text(encoding="utf-8")
    if 'class="matrix-code-rain"' in svg:
        continue

    match = re.search(r'viewBox="([-\d.]+)\s+([-\d.]+)\s+([\d.]+)\s+([\d.]+)"', svg)
    if not match:
        raise SystemExit(f"Could not read SVG viewBox from {path.name}")

    min_x, min_y, width, height = map(float, match.groups())
    seed = zlib.crc32(path.name.encode("utf-8"))
    columns = []
    column_count = int(width // 22) + 1
    row_count = int(height // 22) + 1

    for col in range(column_count):
        x = min_x + 8 + col * 22
        for row in range(row_count):
            index = (seed + col * 31 + row * 17) % len(glyphs)
            glyph = glyphs[index]
            y = min_y + 16 + row * 22
            duration = 1.8 + ((col * 7 + row * 3) % 13) / 10
            delay = -(((col * 19 + row * 11) % 31) / 10)
            cls = "rain-head" if (col + row) % 7 == 0 else "rain-char"
            columns.append(
                f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" '
                f'style="animation-duration:{duration:.1f}s;animation-delay:{delay:.1f}s">'
                f'{glyph}</text>'
            )

    rain_group = (
        '\n  <g class="matrix-code-rain" aria-hidden="true" pointer-events="none">'
        + "\n    ".join(columns)
        + "\n  </g>\n  "
    )
    insertion_point = '<g class="legends">' if '<g class="legends">' in svg else '<g class="cells">'
    if insertion_point not in svg:
        raise SystemExit(f"Could not locate contribution cells in {path.name}")

    svg = svg.replace("</style>", style_addition + "\n  </style>", 1)
    svg = svg.replace(insertion_point, rain_group + insertion_point, 1)
    path.write_text(svg, encoding="utf-8")

print(f"Added Matrix digital rain behind contribution cells in {len(files)} SVGs.")
