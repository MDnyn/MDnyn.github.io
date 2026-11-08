#!/usr/bin/env python3
"""Pixel batik art for the blog: motifs drawn as pixel grids, written as crisp SVG and PNG.

Run from the repo root:  python3 tools/batik.py
Writes assets/img/batik/*.svg and assets/img/favicons/*. Deterministic: same output every run.
"""
import math, random, struct, zlib
from pathlib import Path

OUT = Path("assets/img/batik")
FAV = Path("assets/img/favicons")

P = {
    "magenta": "#b4479f", "violet": "#8a56b8", "sky": "#46b3e0", "cobalt": "#2c66cf",
    "navy": "#2b2c66", "lime": "#b6c339", "yellow": "#e8dc2c", "forest": "#2e5b36",
    "leaf": "#6cb85a", "red": "#d1382b", "orange": "#ef8c29", "amber": "#f6b23a",
    "rose": "#c98aa8", "grey": "#bdbccb",
}
BG = "#f4f2f8"


# ---------- shapes (sets of (x, y) cells, y grows downward) ----------

def petal_edge(t, R):
    """Eight rounded petals: wide at the tips, narrow notches between them."""
    return R * (0.52 + 0.48 * abs(math.cos(4 * t)) ** 0.3)


def flower(R):
    fill, accent = set(), set()
    inner = 0.46 * R
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            r, t = math.hypot(x, y), math.atan2(y, x)
            if r > petal_edge(t, R) + 0.3:
                continue
            if r <= 0.18 * R + 0.4:
                continue
            ring = abs(r - petal_edge(t + math.pi / 8, inner)) < 0.75
            (accent if ring or r < 0.30 * R else fill).add((x, y))
    return fill, accent


def star(R):
    cells = set()
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            ax, ay = abs(x), abs(y)
            if ax + ay <= R * 0.55 or (ax <= 1 and ay <= R) or (ay <= 1 and ax <= R) \
                    or (abs(ax - ay) <= 1 and max(ax, ay) <= R * 0.72):
                if not (ax + ay <= 1):
                    cells.add((x, y))
    return cells


def sparkle(filled=False):
    rows = ["..#..", ".###.", "#####", ".###.", "..#.."] if filled else \
           ["..#..", ".#.#.", "#...#", ".#.#.", "..#.."]
    return {(x - 2, y - 2) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "#"}


def frond(H, W, tier=6):
    """A tall tiered frond, base at y=0 going up to y=-H."""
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
    for h in range(-2, 0):
        cells |= {(-1, -h), (0, -h), (1, -h)}
    return cells


def outline(cells):
    return {(x, y) for (x, y) in cells
            if any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


# ---------- rendering ----------

class Canvas:
    def __init__(self, w, h):
        self.w, self.h, self.layers = w, h, []

    def put(self, cells, x0, y0, color, opacity=1.0):
        pts = {(x + x0, y + y0) for x, y in cells if 0 <= x + x0 < self.w and 0 <= y + y0 < self.h}
        if pts:
            self.layers.append((pts, color, opacity))

    def svg(self, bg=None):
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
               f'shape-rendering="crispEdges" preserveAspectRatio="xMidYMax meet">']
        if bg:
            out.append(f'<rect width="{self.w}" height="{self.h}" fill="{bg}"/>')
        for pts, color, op in self.layers:
            rows = {}
            for x, y in pts:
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
            attr = f' fill-opacity="{op}"' if op < 1 else ""
            out.append(f'<path fill="{color}"{attr} d="{"".join(path)}"/>')
        out.append("</svg>")
        return "".join(out)

    def png(self, scale, bg=None):
        def rgb(h):
            return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
        W, H = self.w * scale, self.h * scale
        base = rgb(bg) + (255,) if bg else (0, 0, 0, 0)
        px = [[list(base) for _ in range(self.w)] for _ in range(self.h)]
        for pts, color, op in self.layers:
            c = rgb(color)
            for x, y in pts:
                cur = px[y][x]
                a = op
                if cur[3] == 0:
                    px[y][x] = [*c, int(255 * a)]
                else:
                    px[y][x] = [round(c[i] * a + cur[i] * (1 - a)) for i in range(3)] + [max(cur[3], int(255 * a))]
        raw = bytearray()
        for y in range(H):
            raw.append(0)
            row = px[y // scale]
            for x in range(W):
                raw.extend(row[x // scale])

        def chunk(t, d):
            return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def flower_on(c, R, x, y, main, accent, op=1.0, hollow=False):
    fill, acc = flower(R)
    if hollow:
        c.put(outline(fill | acc), x, y, main, op)
    else:
        c.put(fill, x, y, main, op)
        c.put(acc, x, y, accent, op)


# ---------- compositions ----------

def garden(w, h, seed, fronds, flowers, sparkles, ghost=0.35):
    rnd = random.Random(seed)
    c = Canvas(w, h)
    for _ in range(sparkles):
        c.put(sparkle(rnd.random() < 0.4), rnd.randrange(3, w - 3), rnd.randrange(3, h // 2),
              rnd.choice([P["grey"], P["sky"], P["rose"]]), 0.35 + rnd.random() * 0.25)
    for x, H, W, col, hollow, op in fronds:
        cells = frond(H, W)
        c.put(outline(cells) if hollow else cells, x, h - 1, P[col], op)
    for x, y, R, main, acc, hollow, op in flowers:
        flower_on(c, R, x, y, P[main], P[acc], op, hollow)
    return c


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    FAV.mkdir(parents=True, exist_ok=True)

    banner = garden(
        240, 60, 7,
        fronds=[(14, 40, 20, "red", False, 0.9), (30, 46, 22, "orange", False, 0.85),
                (52, 30, 16, "leaf", False, ghost_op := 0.45), (74, 38, 18, "rose", True, 1),
                (98, 34, 20, "cobalt", False, 0.95), (122, 44, 22, "lime", True, 1),
                (146, 50, 24, "forest", False, 0.95), (170, 36, 18, "navy", False, 0.9),
                (192, 42, 20, "red", True, 1), (214, 32, 18, "sky", False, 0.6),
                (232, 26, 14, "leaf", False, ghost_op)],
        flowers=[(46, 15, 11, "red", "red", True, 1), (86, 13, 9, "magenta", "violet", False, 1),
                 (136, 12, 10, "sky", "sky", True, 1), (162, 22, 8, "yellow", "amber", False, 1),
                 (204, 13, 11, "cobalt", "sky", False, 1), (114, 24, 6, "violet", "magenta", False, 0.5)],
        sparkles=26)
    (OUT / "banner.svg").write_text(banner.svg())

    side = garden(
        64, 72, 11,
        fronds=[(8, 38, 16, "orange", False, 0.9), (22, 48, 18, "forest", False, 0.95),
                (38, 34, 16, "cobalt", False, 0.9), (52, 44, 18, "red", True, 1),
                (60, 28, 12, "lime", True, 0.9)],
        flowers=[(14, 12, 7, "magenta", "violet", False, 1), (46, 9, 6, "sky", "sky", True, 1),
                 (32, 20, 5, "yellow", "amber", False, 0.9)],
        sparkles=10)
    (OUT / "sidebar.svg").write_text(side.svg())

    tile = Canvas(96, 96)
    rnd = random.Random(3)
    for x, y in ((12, 14), (60, 22), (34, 58), (82, 70), (18, 84), (70, 46)):
        tile.put(sparkle(rnd.random() < 0.5), x, y, rnd.choice([P["grey"], P["rose"], P["sky"]]), 0.18)
    flower_on(tile, 6, 44, 30, P["violet"], P["rose"], 0.07)
    flower_on(tile, 5, 84, 88, P["sky"], P["sky"], 0.08, hollow=True)
    (OUT / "tile.svg").write_text(tile.svg())

    colors = [("magenta", "violet"), ("cobalt", "sky"), ("red", "red"), ("lime", "lime"),
              ("orange", "amber"), ("sky", "sky")]
    for name, (main_c, acc_c) in enumerate(colors):
        c = Canvas(19, 19)
        flower_on(c, 9, 9, 9, P[main_c], P[acc_c], hollow=True)
        (OUT / f"flower-line-{name}.svg").write_text(c.svg())
    mark = Canvas(13, 13)
    flower_on(mark, 6, 6, 6, P["magenta"], P["cobalt"])
    (OUT / "mark.svg").write_text(mark.svg())

    av = Canvas(29, 29)
    flower_on(av, 12, 14, 14, P["magenta"], P["cobalt"])
    for x, y in ((3, 3), (25, 4), (4, 25), (25, 25)):
        av.put(sparkle(), x, y, P["sky"], 0.8)
    (OUT / "avatar.svg").write_text(av.svg(bg=BG))

    icon = Canvas(19, 19)
    flower_on(icon, 9, 9, 9, P["magenta"], P["cobalt"])
    (FAV / "favicon.svg").write_text(icon.svg())
    (FAV / "favicon-96x96.png").write_bytes(Canvas_scaled(icon, 96))
    padded = Canvas(23, 23)
    padded.layers = [({(x + 2, y + 2) for x, y in pts}, c, o) for pts, c, o in icon.layers]
    (FAV / "apple-touch-icon.png").write_bytes(Canvas_scaled(padded, 180, bg=BG))
    (FAV / "web-app-manifest-192x192.png").write_bytes(Canvas_scaled(padded, 192, bg=BG))
    (FAV / "web-app-manifest-512x512.png").write_bytes(Canvas_scaled(padded, 512, bg=BG))
    png32 = Canvas_scaled(icon, 32)
    ico = struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHII", 32, 32, 0, 0, 1, 32, len(png32), 22) + png32
    (FAV / "favicon.ico").write_bytes(ico)
    print("wrote", sorted(p.name for p in OUT.iterdir()), sorted(p.name for p in FAV.iterdir()))


def Canvas_scaled(c, size, bg=None):
    """Render to exactly size x size by nearest-neighbour from the cell grid."""
    scale = max(1, size // c.w)
    big = c.png(scale, bg)
    if c.w * scale == size:
        return big
    pad = Canvas(-(-size // scale), -(-size // scale))
    off = (pad.w - c.w) // 2
    pad.layers = [({(x + off, y + off) for x, y in pts}, col, o) for pts, col, o in c.layers]
    out = pad.png(scale, bg)
    return out if pad.w * scale == size else crop_png(out, pad.w * scale, size)


def crop_png(data, have, want):
    i, idat = 8, b""
    while i < len(data):
        n = struct.unpack(">I", data[i:i + 4])[0]
        if data[i + 4:i + 8] == b"IDAT":
            idat += data[i + 8:i + 8 + n]
        i += 12 + n
    raw, stride = zlib.decompress(idat), have * 4 + 1
    off = (have - want) // 2
    rows = bytearray()
    for y in range(off, off + want):
        rows.append(0)
        rows.extend(raw[y * stride + 1 + off * 4: y * stride + 1 + (off + want) * 4])

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", want, want, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    main()
