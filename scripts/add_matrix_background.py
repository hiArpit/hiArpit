#!/usr/bin/env python3
"""Add a restrained, animated Matrix rain backdrop to contribution SVGs."""

from pathlib import Path
import re
import sys
import zlib

dist = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
glyphs = "アイウエオカキクケコサシスセソタチツテトナニヌネノ0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
style_addition = """
    @keyframes matrixDigitalRain {
      0% { transform: translateY(-8px); opacity: 0; }
      22% { opacity: 0.40; }
      82% { opacity: 0.28; }
      100% { transform: translateY(9px); opacity: 0; }
    }
    .matrix-code-rain text {
      font-family: monospace;
      font-size: 9px;
      fill: #00b83d;
      opacity: 0.36;
      animation: matrixDigitalRain 3s linear infinite;
    }
    .matrix-code-rain text.rain-head {
      fill: #9dffb0;
      opacity: 0.58;
      font-weight: bold;
    }
    rect.cell.rain-loop { fill-opacity: 0.46; }
    rect.cell.lock-1, rect.cell.lock-2, rect.cell.lock-3, rect.cell.lock-4 { fill-opacity: 0.96; }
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
    x_start = min_x + 42
    y_start = min_y + 42
    x_spacing = 38
    y_spacing = 15
    column_count = max(1, int((width - 52) // x_spacing))
    row_count = max(1, int((height - 48) // y_spacing))

    for col in range(column_count):
        x = x_start + col * x_spacing
        duration = 2.8 + ((col * 7) % 10) / 10
        for row in range(row_count):
            index = (seed + col * 31 + row * 17) % len(glyphs)
            glyph = glyphs[index]
            y = y_start + row * y_spacing
            delay = -((row * duration / row_count + col * 0.17) % duration)
            cls = "rain-head" if row == 0 and col % 4 == 1 else "rain-char"
            columns.append(
                f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" '
                f'style="animation-duration:{duration:.1f}s;animation-delay:{delay:.2f}s">'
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

print(f"Added subtle Matrix rain behind contribution cells in {len(files)} SVGs.")
