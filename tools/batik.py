#!/usr/bin/env python3
"""Pixel batik accents for the blog, drawn as pixel grids and written as crisp SVG.

Run from the repo root:  python3 tools/batik.py
Writes assets/img/batik/banner.svg (the frond strip over the post list) and mark.svg (the heading
diamond). Deterministic. The avatar and favicons are cut from the DP, not generated here.
"""
from pathlib import Path

OUT = Path("assets/img/batik")

INK, FOREST, RUST, OCHRE, VIOLET = "#1f2a44", "#2e5b36", "#a8452f", "#b8902f", "#6a4bdc"

DIAMOND = ["...#...", "..#.#..", ".#...#.", "#..#..#", ".#...#.", "..#.#..", "...#..."]


def frond(H, W, tier=6):
    """A tall tiered frond with a diamond lattice, base at y=0 going up to y=-H."""
    cells = set()
    for h in range(H):
        taper = (1 - h / H) ** 0.85
        saw = 0.62 + 0.38 * ((h % tier) / tier)
        hw = max(1, int(round(W / 2 * taper * saw)))
        for x in range(-hw, hw + 1):
            if abs(x) < hw - 1 and (abs(x) + h) % 5 == 0:
                continue
            cells.add((x, -h))
    for h in range(H, H + 5):
        cells.add((0, -h))
    cells |= {(-1, -(H + 2)), (1, -(H + 2))}
    return cells


def outline(cells):
    return {(x, y) for (x, y) in cells
            if any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def svg(w, h, layers):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
           f'shape-rendering="crispEdges" preserveAspectRatio="xMidYMax meet">']
    for cells, color in layers:
        rows = {}
        for x, y in cells:
            if 0 <= x < w and 0 <= y < h:
                rows.setdefault(y, []).append(x)
        path = []
        for y in sorted(rows):
            xs = sorted(rows[y])
            start = prev = xs[0]
            for x in xs[1:] + [None]:
                if x is not None and x == prev + 1:
                    prev = x
                    continue
                path.append(f"M{start} {y}h{prev - start + 1}v1h-{prev - start + 1}z")
                if x is not None:
                    start = prev = x
        out.append(f'<path fill="{color}" d="{"".join(path)}"/>')
    out.append("</svg>")
    return "".join(out)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for stale in OUT.glob("*.svg"):
        stale.unlink()

    w, h = 240, 26
    row = [(10, 16, 10, INK, False), (26, 21, 12, FOREST, False), (42, 13, 9, RUST, True),
           (58, 19, 11, VIOLET, False), (74, 14, 9, OCHRE, True), (90, 22, 12, INK, False),
           (106, 15, 10, FOREST, True), (122, 18, 11, RUST, False), (138, 13, 9, VIOLET, True),
           (154, 21, 12, FOREST, False), (170, 16, 10, OCHRE, False), (186, 19, 11, INK, True),
           (202, 14, 9, VIOLET, False), (218, 20, 12, RUST, True), (232, 15, 10, FOREST, False)]
    layers = []
    for x, H, W, color, hollow in row:
        cells = frond(H, W)
        layers.append(({(cx + x, cy + h - 1) for cx, cy in (outline(cells) if hollow else cells)}, color))
    (OUT / "banner.svg").write_text(svg(w, h, layers))

    mark = {(x, y) for y, r in enumerate(DIAMOND) for x, ch in enumerate(r) if ch == "#"}
    (OUT / "mark.svg").write_text(svg(7, 7, [(mark, VIOLET)]))
    print("wrote", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
