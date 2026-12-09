#!/usr/bin/env python3
"""Add a restrained, animated Matrix rain backdrop to contribution SVGs."""

from pathlib import Path
import re
import sys
import zlib

dist = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
glyphs = "アイウエオカキクケコサシスセソタチツテトナニヌネノ0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
style_addition = """
    @keyframes matrixDigitalRainEdge {
      0% { transform: translateY(-7px); opacity: 0; }
      22% { opacity: 0.72; }
      82% { opacity: 0.44; }
      100% { transform: translateY(8px); opacity: 0; }
    }
    @keyframes matrixDigitalRainSoft {
      0% { transform: translateY(-7px); opacity: 0; }
      22% { opacity: 0.34; }
      82% { opacity: 0.20; }
      100% { transform: translateY(8px); opacity: 0; }
    }
    @keyframes matrixDigitalRainHead {
      0% { transform: translateY(-7px); opacity: 0; }
      22% { opacity: 0.96; }
      82% { opacity: 0.72; }
      100% { transform: translateY(8px); opacity: 0; }
    }
    .matrix-code-rain text {
      font-family: monospace;
      font-size: 9px;
    }
    .matrix-code-rain text.rain-edge {
      fill: #00e944;
      animation: matrixDigitalRainEdge 3.2s linear infinite;
    }
    .matrix-code-rain text.rain-soft {
      fill: #00c83a;
      animation: matrixDigitalRainSoft 3.2s linear infinite;
    }
    .matrix-code-rain text.rain-edge.rain-head,
    .matrix-code-rain text.rain-soft.rain-head {
      fill: #c8ffd2;
      font-weight: bold;
      animation-name: matrixDigitalRainHead;
    }
    rect.cell.rain-loop { fill-opacity: 0.34; }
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

    # Bright streams frame the sides while a denser, softer rain crosses the calendar.
    left_edge = [min_x + 34 + i * 24 for i in range(6)]
    right_edge = [min_x + width - 34 - i * 24 for i in range(6)]
    center = []
    x = min_x + 190
    while x < min_x + width - 190:
        center.append(x)
        x += 68
    column_positions = [(x, "rain-edge") for x in left_edge + right_edge]
    column_positions += [(x, "rain-soft") for x in center]

    y_start = min_y + 48
    y_spacing = 14
    row_count = max(1, int((height - 62) // y_spacing) + 1)

    for col, (x, strength) in enumerate(column_positions):
        duration = 3.0 + ((col * 7) % 9) / 10
        for row in range(row_count):
            index = (seed + col * 31 + row * 17) % len(glyphs)
            glyph = glyphs[index]
            y = y_start + row * y_spacing
            delay = -((row * duration / row_count + col * 0.19) % duration)
            head = " rain-head" if row == 0 and col % 3 == 1 else ""
            columns.append(
                f'<text class="{strength}{head}" x="{x:.1f}" y="{y:.1f}" '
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

print(f"Added balanced Matrix rain behind contribution cells in {len(files)} SVGs.")
