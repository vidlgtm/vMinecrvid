"""150 procedural world elements: 15 kinds x 10 variants (SPEC S8)."""

from catalog import prop_kinds, prop_variants

VAR = {  # variant -> (width, height, lean, broken, mossy, ornate, twin)
    "Small": (.7, .7, 0, 0, 0, 0, 0),
    "Tall": (.9, 1.6, 0, 0, 0, 0, 0),
    "Wide": (1.6, 1.0, 0, 0, 0, 0, 0),
    "Broken": (1.0, 1.0, 0, 1, 0, 0, 0),
    "Grand": (1.4, 1.45, 0, 0, 0, 1, 0),
    "Mossy": (1.0, 1.0, 0, 0, 1, 0, 0),
    "Ornate": (1.1, 1.15, 0, 0, 0, 1, 0),
    "Twin": (.9, .9, 0, 0, 0, 0, 1),
    "Slim": (.6, 1.25, 0, 0, 0, 0, 0),
    "Old": (1.0, 1.0, .08, 0, 1, 0, 0),
}


def build(B, kind, variant, x, y, z, pal):
    """Add one element standing on the ground at (x, y, z). pal: stone, wood, roof, accent colours."""
    W, H, lean, broken, mossy, ornate, twin = VAR[variant]
    stone, wood, roof, acc = pal
    top = [0.0]

    def b(dx, dy, dz, w, h, d, col, tex=0.3):
        if broken and dy > 0.55 * 3.0 * H * 0.6 and ((int(dx * 7 + dy * 13 + dz * 5) % 3) != 0):
            return
        top[0] = max(top[0], dy + h)
        B((x + dx + dy * lean, y + dy + h / 2, z + dz), (w, h, d), col, tex)

    def one(ox):
        def c(dx, dy, dz, w, h, d, col, tex=0.3):
            b(dx + ox, dy, dz, w, h, d, col, tex)

        if kind == "Hut":
            c(0, 0, 0, 2 * W, 1.3 * H, 2 * W, wood)
            for j in range(3):
                c(0, 1.3 * H + j * 0.4, 0, (2.5 - j * 0.8) * W, 0.4, (2.5 - j * 0.8) * W, roof)
            c(0, 0, W + 0.01, 0.5, 0.9, 0.05, "2c1d14")
            c(0.6 * W, 0.7, W + 0.01, 0.3, 0.3, 0.05, "ffcf5a", -1)
        elif kind == "Watchtower":
            for sx in (-1, 1):
                for sz in (-1, 1):
                    c(sx * 0.7 * W, 0, sz * 0.7 * W, 0.2, 3.4 * H, 0.2, wood)
            c(0, 3.4 * H, 0, 2.0 * W, 0.2, 2.0 * W, stone)
            c(0, 3.6 * H, 0, 1.6 * W, 0.8, 1.6 * W, wood)
            for j in range(2):
                c(0, 4.4 * H + j * 0.35, 0, (2.2 - j * 0.9) * W, 0.35, (2.2 - j * 0.9) * W, roof)
        elif kind == "Lighthouse":
            for j in range(6):
                s = (1.9 - j * 0.2) * W
                c(0, j * 0.8 * H, 0, s, 0.8 * H, s, acc if j % 2 else "f4f1ea")
            c(0, 4.8 * H, 0, 1.0 * W, 0.6, 1.0 * W, "fff2a0", -1)
            c(0, 5.4 * H, 0, 1.4 * W, 0.2, 1.4 * W, roof)
        elif kind == "Windmill":
            c(0, 0, 0, 1.8 * W, 2.4 * H, 1.8 * W, stone)
            c(0, 2.4 * H, 0, 1.3 * W, 0.7, 1.3 * W, roof)
            for k in range(4):
                if k % 2:
                    c(0, 2.5 * H, 1.0 * W, 0.12, 2.6 * W, 0.05, wood)
                else:
                    c(0, 2.5 * H, 1.0 * W, 2.6 * W, 0.12, 0.05, wood)
            c(0, 2.5 * H, 0.95 * W, 0.3, 0.3, 0.2, acc)
        elif kind == "Bridge":
            c(0, 0.4, 0, 1.4, 0.15, 4.0 * W, wood)
            for sz in (-1.9, 1.9):
                for sx in (-0.65, 0.65):
                    c(sx * W, 0, sz * W, 0.16, 1.0 * H, 0.16, wood)
            for sx in (-0.65, 0.65):
                c(sx * W, 0.9 * H, 0, 0.08, 0.1, 3.8 * W, acc)
        elif kind == "Fountain":
            c(0, 0, 0, 2.6 * W, 0.35, 2.6 * W, stone)
            c(0, 0.35, 0, 2.0 * W, 0.2, 2.0 * W, "5fb4e8", -0.2)
            c(0, 0.35, 0, 0.4, 1.2 * H, 0.4, stone)
            c(0, 1.5 * H, 0, 0.9 * W, 0.2, 0.9 * W, stone)
        elif kind == "Obelisk":
            for j in range(5):
                s = (1.1 - j * 0.15) * W
                c(0, j * 0.7 * H, 0, s, 0.7 * H, s, stone)
            c(0, 3.5 * H, 0, 0.3 * W, 0.35, 0.3 * W, acc, -0.6)
        elif kind == "Campfire":
            for j in range(4):
                c(0.25 * (j - 1.5), 0.0, 0.0, 0.14 * W, 0.14, 0.8 * W, wood)
            c(0, 0.14, 0, 0.5 * W, 0.6 * H, 0.5 * W, "ff9a2a", -1)
            c(0, 0.5, 0, 0.25 * W, 0.6 * H, 0.25 * W, "ffe36a", -1)
            for sx in (-1, 1):
                c(sx * 0.7 * W, 0, 0.3, 0.3, 0.25, 0.3, stone)
        elif kind == "Market stall":
            for sx in (-1, 1):
                c(sx * 1.0 * W, 0, 0.6, 0.12, 2.0 * H, 0.12, wood)
                c(sx * 1.0 * W, 0, -0.6, 0.12, 1.6 * H, 0.12, wood)
            c(0, 0.8, 0, 2.2 * W, 0.1, 1.2, wood)
            for j in range(5):
                c(-0.9 * W + j * 0.45 * W, 1.7 * H + 0.08 * j * 0.0, 0.0, 0.45 * W, 0.08, 1.6, acc if j % 2 else "f4f1ea")
            c(0, 0.9, 0.2, 0.5, 0.25, 0.3, "d84a3a")
        elif kind == "Cart":
            c(0, 0.45, 0, 1.2 * W, 0.4 * H, 2.0 * W, wood)
            for sx in (-1, 1):
                c(sx * 0.7 * W, 0.1, 0.5, 0.1, 0.7, 0.7, "3a2a1c")
                c(sx * 0.7 * W, 0.1, -0.5, 0.1, 0.7, 0.7, "3a2a1c")
            c(0, 0.6, 1.5 * W, 0.08, 0.08, 1.2, wood)
            c(0, 0.85 * H, -0.2, 0.9 * W, 0.4, 1.0, acc)
        elif kind == "Boat":
            c(0, 0.0, 0, 1.0 * W, 0.3, 3.0 * W, wood)
            c(0, 0.3, 0, 1.3 * W, 0.3, 2.4 * W, wood)
            c(0, 0.6, 0, 1.5 * W, 0.2, 1.6 * W, wood * 0.9)
            c(0, 0.8, 0, 0.1, 2.6 * H, 0.1, "3a2a1c")
            c(0, 1.4 * H, 0.2, 0.05, 1.6 * H, 1.0 * W, "f4f1ea")
        elif kind == "Banner post":
            c(0, 0, 0, 0.14, 3.0 * H, 0.14, wood)
            c(0.5 * W, 2.0 * H, 0, 1.0 * W, 0.9, 0.05, acc)
            c(0.5 * W, 2.0 * H + 0.15, 0.03, 0.4 * W, 0.3, 0.03, "ffe48a")
        elif kind == "Ruin arch":
            for sx in (-1, 1):
                c(sx * 1.2 * W, 0, 0, 0.6, 2.6 * H, 0.6, stone)
            c(0, 2.6 * H, 0, 3.0 * W, 0.5, 0.7, stone * 0.9)
            c(0, 3.1 * H, 0, 1.0 * W, 0.4, 0.5, stone * 0.8)
        elif kind == "Crystal cluster":
            for j, (dx, dz, hh) in enumerate([(0, 0, 2.0), (0.5, 0.2, 1.3), (-0.5, -0.1, 1.5), (0.1, -0.5, 1.0)]):
                c(dx * W, 0, dz * W, 0.32 * W, hh * H, 0.32 * W, acc, -0.5)
        elif kind == "Lantern post":
            c(0, 0, 0, 0.12, 2.4 * H, 0.12, "2f2c33")
            c(0, 2.4 * H, 0, 0.5 * W, 0.5, 0.5 * W, "ffd966", -1)
            c(0, 2.9 * H, 0, 0.7 * W, 0.1, 0.7 * W, "2f2c33")
        if mossy:
            c(0.2, top[0], 0.1, 0.5, 0.12, 0.5, "4e8a2a", 0.4)
            c(-0.3, 0.2, 0.0, 0.4, 0.15, 0.4, "4e8a2a", 0.4)
        if ornate:
            c(0, 0.5, 0.0, 0.2 * W + 0.1, 0.12, 0.2 * W + 0.1, "f6d36a", -0.3)

    one(-1.4 * W if twin else 0)
    if twin:
        one(1.4 * W)
    return top[0]


def fingerprint(kind, variant):
    out = []

    def B(p, s, c, tex=0.3, R=None):
        out.append((round(p[0], 3), round(p[1], 3), round(p[2], 3), round(s[0], 3), round(s[1], 3), round(s[2], 3)))

    import numpy as np
    pal = (np.array([120, 120, 120.0]), np.array([100, 70, 40.0]), np.array([150, 60, 50.0]), np.array([50, 150, 200.0]))
    build(B, kind, variant, 0, 0, 0, pal)
    return tuple(out)
