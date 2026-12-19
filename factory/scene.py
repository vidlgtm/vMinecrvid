from math import sin, cos, pi, sqrt
import numpy as np, random
from functools import lru_cache
from catalog import worlds, actions, cameras

# sky, atmospheric haze, sun, grass, foliage, accent, path, masonry, roof
palettes = [
    "238fff ffe7ac fff4b1 85bf37 4d9f24 b4d932 dbac64 999298 394861",
    "599edf ffe9db fffbe6 dceefa 24658a 82cbe0 bbd2ed 7897b3 26466a",
    "652355 ff8336 ffd643 4c3341 8c2638 ff6625 793d38 4c4059 231d35",
    "e98743 ffeeb1 ffffab eeba69 779344 fbd26c f5ce89 d08751 9c5743",
    "9682ed ffdace fffcde 9aca55 f770ae ffaecf eeba95 b793a8 593960",
    "102754 768bd4 f5faff 225568 164472 36b4c7 486580 565c7f 272755",
    "ff8b33 ffedac ffffcc b78d28 b33614 fca515 c28948 8d7058 702611",
    "4352cc f4bcff ffeafe 6046ab 893dc4 22e6ff 9989db 7971bf 263986",
    "263247 a0b4bd e1eaff 486851 193b3c 7f9870 777368 525563 28314a",
    "2aabc9 fff4bb fffab6 eac14c 449384 ffc950 eca262 f8d6a4 328b99",
]


@lru_cache(None)
def color(s):
    return np.array([int(s[i : i + 2], 16) for i in (0, 2, 4)])


def yaw(a):
    return np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])


def pitch(a):
    return np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])


def roll(a):
    return np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])


I = np.eye(3)


class Stage:
    def __init__(self, s):
        self.s = s
        self.i = i = worlds.index(s["world"])
        self.a = actions.index(s["action"])
        self.cam = cameras.index(s["camera"])
        self.list = []
        self.r = r = random.Random(i + 333)
        sky, fog, sun, g, l, h, path, stone, roof = map(color, palettes[i].split())
        self.sky = [sky, fog, sun]
        B = self.box
        # Sky layers and mountain ridges
        for k in range(45):
            x = r.uniform(-50, 44)
            z = r.uniform(-43, -22)
            y = r.uniform(5, 17)
            for j in range(3):
                B(
                    (x + j * 2, y + j * 0.36, z + j),
                    (r.uniform(3, 10), 0.46, 2),
                    "fff5df" if i not in (2, 5, 8) else "91739b",
                    0,
                )
        for x in range(-46, 39, 2):
            y = 2.7 + 1.7 * sin(x * 0.46 + i) + r.random() * 2
            for j in range(3):
                B(
                    (x, y * 0.5 - j * 2, -30 + j * 3),
                    (2, y + 2, 5),
                    stone * (0.8 + j * 0.09),
                    0.23,
                )
        # Clear runway |x|<2.5 for all shots
        for z in range(-24, 8):
            for x in range(-19, 14):
                if abs(x) > 2 and z > -11:
                    level = max(
                        0, int((abs(x) - 2) * 0.37 + 0.55 * sin(z * 0.8 + x * 0.3))
                    )
                else:
                    level = 0
                if z < -11:
                    level = max(0, int((-z - 11) * 0.145))
                top = (
                    path if abs(x - 0.56 * sin(z * 0.75)) < r.uniform(0.72, 1.67) else g
                )
                B((x, level - 0.63, z), (1, 1.1, 1), "795037", 0.49)
                B(
                    (x, level - 0.075, z),
                    (1, 0.15, 1),
                    top * r.uniform(0.85, 1.07),
                    0.39,
                )
                if (
                    abs(x) >= 4
                    and z > -10
                    and r.random() < 0.115
                    and not (x > 0 and z > 0)
                ):
                    ht = r.randint(2, 4)
                    if i in (2, 7, 8):
                        for j in range(3):
                            B(
                                (x + 0.41 * j, level + ht * 0.34, z + 0.18 * j),
                                (0.48, ht * 0.72 + j * 0.38, 0.56),
                                [l, h, stone][j],
                                0.32,
                                roll(0.23 - j * 0.26),
                            )
                        continue
                    if i == 3:
                        B((x, level + ht / 2, z), (0.83, ht, 0.83), stone, 0.34)
                        B((x, level + ht, z), (1.3, 0.33, 1.3), path, 0.25)
                        continue
                    B((x, level + ht / 2, z), (0.66, ht, 0.66), "694328", 0.52)
                    for j in range(4):
                        size = (
                            3.1 - j * 0.61
                            if i in (1, 5, 8)
                            else [2.4, 3.4, 2.8, 1.6][j]
                        )
                        B(
                            (x, level + ht - 1 + j * 0.73, z),
                            (size, 0.88, size),
                            l * (0.7 + j * 0.12),
                            0.54,
                        )
                        for sign in [-1, 1]:
                            B(
                                (
                                    x + sign * size * 0.47,
                                    level + ht - 1 + j * 0.73,
                                    z + 0.27,
                                ),
                                (0.73, 0.66, size * 0.69),
                                l * r.uniform(0.83, 1.3),
                                0.5,
                            )
                elif top is g and abs(x) >= 2 and z > -10 and r.random() < 0.68:
                    for j in range(4):
                        hh = r.uniform(0.1, 0.38)
                        xx = x + r.uniform(-0.38, 0.38)
                        zz = z + r.uniform(-0.38, 0.38)
                        B(
                            (xx, level + hh / 2, zz),
                            (0.055, hh, 0.05),
                            h if j % 2 else l,
                            0.22,
                        )
                        if r.random() < 0.16:
                            B(
                                (xx, level + hh, zz),
                                (0.13, 0.13, 0.13),
                                r.choice(["fff5bd", "ff6b33", "fff04b"]),
                                -0.1,
                            )
        # Fortifications, windows and tapered caps
        for x, z, ht in [(-1, -21, 6), (3, -23, 9), (7, -21, 5), (-15, -24, 4)]:
            if i in (1, 4, 6, 7):
                continue
            if i in (3, 9):
                for j in range(9):
                    B((x, j * 0.63, z), (8.8 - j, 0.66, 8.8 - j), stone, 0.33)
                continue
            ht *= 0.53 if i != 3 else 0.55
            B((x, ht / 2, z), (2.8, ht, 2.8), stone, 0.38)
            B((x, ht - 0.53, z), (3.35, 0.47, 3.35), stone * 0.83, 0.28)
            for j in range(6):
                B(
                    (x, ht + 0.3 + j * 0.55, z),
                    (3.7 - 0.6 * j, 0.6, 3.7 - 0.6 * j),
                    roof if i != 3 else stone,
                    0.31,
                )
            for j in (-0.6, 0.6):
                B((x + j, ht - 1.75, z + 1.41), (0.4, 1.03, 0.05), "38263c")
                B((x + j, ht - 1.7, z + 1.45), (0.23, 0.77, 0.04), "ffbe42", -1)
            B((x, ht + 3.9, z), (0.09, 1.6, 0.09), "493534")
            B((x + 0.62, ht + 4.2, z), (1.2, 0.69, 0.09), "e93726", 0.25)
        for x in range(-4, 11) if i in (0, 5, 8) else []:
            if x not in (-4, -3):
                B((x, 1.19, -20), (1, 2.38 + x % 2 * 0.44, 1), stone, 0.32)
        self.base = np.array(self.list, dtype="f")
        self.spark = [
            (r.uniform(-4, 3), r.random() * 3.3, r.uniform(-7, 0.7)) for _ in range(80)
        ]

    def box(self, p, size, c, tex=0.09, R=I):
        if type(c) == str:
            c = color(c)
        self.list.append([*p, *((R.T * np.array(size)[:, None] * 0.5).flat), *c, tex])

    def frame(self, t, duration, mouth, portrait=False):
        self.list = []
        B = self.box
        u = t / duration
        a = self.a
        hero = self.s["hero"]
        phase = t * 10 + 0.85
        walk = sin(phase)
        speed = [2, 2, 0, 1.9, 0, 0, 2.35, 0, 0, 2.5][a]
        z = speed * (t - duration) * min(1, 3.2 / (duration * max(0.01, speed)))
        jump = 0
        turn = 0
        attack = 0.23 * sin(t * 5)
        lift = 0.65
        q = (t + 0.05) % 1.55
        leap = max(0, 1 - ((q - 0.63) / 0.51) ** 2)
        if not speed:
            walk = 0.14 * sin(t * 5)
        if a in (1, 3, 5):
            jump = leap * (0.79 if a == 1 else 1.26)
            turn = leap * 0.55
            lift += leap * 1.3
        if a == 2:
            turn = 2 * pi * (u * 2 - sin(4 * pi * u) / (4 * pi))
            attack = sin(t * 7)
            lift = 1.24
        if a == 4:
            turn = 0.67 * sin(t * 3)
            lift = 0.2
        if a == 5:
            lift = 2.7 * leap + 0.25
        if a == 6:
            turn = 0.46 * cos(t * 5)
            lift = 0.1
        if a == 7:
            lift = 1.3 + 0.35 * cos(t * 7)
            attack = -0.65
        if a == 8:
            lift = 2.38 + 0.21 * sin(t * 9)
        R = yaw(turn - 0.19 + 0.09 * walk)
        ang = 0.65 * walk
        foot = 0.74 * cos(ang) + 0.18 * abs(sin(ang))
        root = np.array([0, foot + jump, z])
        # Small grounded woodland companions outside the central path.
        if self.i in (0, 1, 4, 6):
            fox = self.i in (0, 6)
            x = 1.48 if fox else -1.52
            b = -6.4 + 1.9 * u
            fur = "eb6726" if fox else "e8e5e1"
            B((x, 0.31, b), (0.31, 0.28, 0.61), fur, 0.27)
            B((x, 0.51, b + 0.24), (0.39, 0.34, 0.35), fur, 0.24)
            for side in (-1, 1):
                B(
                    (x + side * 0.13, 0.71, b + 0.19),
                    (0.09, 0.14 if fox else 0.34, 0.1),
                    fur,
                )
                B((x + side * 0.11, 0.53, b + 0.42), (0.049, 0.049, 0.029), "171523")
                for k in (-1, 1):
                    up = max(0, sin(t * 11) * k * side) * 0.08
                    B(
                        (
                            x + side * 0.092,
                            0.104 + up,
                            b + 0.213 * k + 0.054 * cos(t * 11) * k * side,
                        ),
                        (0.09, 0.208, 0.09),
                        "392e29" if fox else fur,
                    )
            B((x, 0.43, b + 0.44), (0.23, 0.12, 0.1), "fff1d6")
            B((x, 0.46, b + 0.51), (0.079, 0.047, 0.054), "27212a")
            B(
                (x, 0.41, b - 0.38),
                (0.16, 0.16, 0.36 if fox else 0.16),
                fur,
                0.11,
                pitch(0.41),
            )
        first_body = len(self.list)
        skin = color(["e7a06c", "ab6443", "ffd09a", "cc8059", "fbb882"][hero % 5])
        hair = color(
            ["46271d", "221c2b", "d79a50", "3a2020", "5c3021", "ded2bd", "16243a"][
                hero // 3 % 7
            ]
        )
        cloth = color(
            [
                "247579",
                "693e96",
                "2673ab",
                "cd6830",
                "254e68",
                "6e3238",
                "46554d",
                "a94432",
                "35558b",
                "434552",
                "50643f",
                "224754",
            ][hero % 12]
        )
        trim = color(["ffb638", "6cffff", "e8ebff", "ff6544", "c2fe60"][hero // 4 % 5])
        dark = "202033"
        steel = "758899"
        scarf = ["e33122", "e4b022", "563abb", "197cad", "28946a"][hero // 13 % 5]

        def part(x, y, b, w, h, d, c, S=I, P=root, T=R, tex=0.13):
            B(P + T @ np.array([x, y, b]), (w, h, d), c, tex, T @ S)

        for sign in [-1, 1]:
            T = R @ pitch(sign * ang)
            P = root + R @ np.array([sign * 0.142, 0, 0])
            part(0, -0.25, 0, 0.273, 0.5, 0.28, dark, I, P, T)
            part(0, -0.565, 0.02, 0.28, 0.27, 0.32, "533832", I, P, T)
            part(0, -0.71, 0.02, 0.29, 0.06, 0.32, dark, I, P, T)
            part(0, -0.46, 0.02, 0.29, 0.065, 0.32, steel, I, P, T)
        part(0, 0.326, 0, 0.56, 0.66, 0.33, cloth)
        part(0, 0.106, 0, 0.59, 0.109, 0.36, "492f29")
        part(0, 0.106, 0.19, 0.13, 0.096, 0.035, "ffba48")
        part(0, 0.37, 0.17, 0.085, 0.48, 0.024, dark)
        part(0, 0.391, 0.199, 0.093, 0.59, 0.03, "754432", roll(-0.71))
        part(0.04, 0.36, 0.227, 0.09, 0.1, 0.03, trim, roll(-0.71))
        part(0, 0.63, 0, 0.65, 0.145, 0.46, scarf)
        part(-0.12, 0.554, 0.203, 0.28, 0.09, 0.05, scarf)
        for sign in [-1, 1]:
            P = root + R @ np.array([sign * 0.424, 0.56, 0])
            T = (
                R
                @ roll(sign * (0.14 + (0.23 if sign < 0 else 0)))
                @ pitch(-(lift + walk * 0.35) if sign < 0 else ang)
            )
            # Local -Y rotated towards +Z
            for yy, wide, high, c in [
                (-0.24, 0.238, 0.51, cloth),
                (-0.025, 0.284, 0.216, steel),
                (-0.119, 0.295, 0.062, trim),
                (-0.425, 0.255, 0.185, "59372a"),
                (-0.57, 0.23, 0.15, skin),
            ]:
                part(0, yy, 0, wide, high, wide, c, I, P, T)
            if sign < 0:
                hand = P + T @ np.array([0, -0.56, 0])
                S = R @ roll(0.91 + attack) @ pitch(0.28)

                def weapon(y, w, h, d, c, x=0):
                    part(x, y, 0, w, h, d, c, I, hand, S)

                weapon(0.06, 0.078, 0.48, 0.08, "392433")
                weapon(-0.19, 0.115, 0.096, 0.115, trim)
                weapon(0.279, 0.406, 0.09, 0.109, "d89323")
                weapon(0.213, 0.125, 0.126, 0.13, trim)
                if a in (5, 8):
                    weapon(0.56, 0.114, 0.5, 0.11, "603925")
                    weapon(0.82, 0.43, 0.39, 0.37, trim)
                    weapon(0.82, 0.45, 0.14, 0.39, "fff298")
                else:
                    weapon(0.705, 0.155, 0.77, 0.072, "184c62")
                    weapon(0.711, 0.1, 0.75, 0.09, "42f3ea")
                    weapon(0.711, 0.038, 0.75, 0.094, "cdffff", -0.039)
                    weapon(1.115, 0.084, 0.08, 0.08, "74ffff")
        P = root + np.array([0, 1.005, 0])
        T = R @ yaw(0.3 + 0.17 * cos(t * 3)) @ pitch(0.045 * sin(t * 6))

        def head(x, y, z, w, h, d, c):
            part(x, y, z, w, h, d, c, I, P, T)

        head(0, 0, 0, 0.635, 0.63, 0.602, skin)
        head(0, 0.255, -0.015, 0.708, 0.238, 0.704, hair)
        head(0, 0.06, -0.268, 0.684, 0.48, 0.19, hair)
        for j in range(8):
            hh = [0.19, 0.11, 0.08, 0.04, 0.10, 0.15, 0.068, 0.18][(j + hero // 20) % 8]
            head(
                -0.297 + j * 0.085,
                0.15 - hh / 2,
                0.318,
                0.086,
                hh,
                0.061,
                hair * (0.85 + 0.08 * (j % 4)),
            )
        for s in [-1, 1]:
            head(0.308 * s, 0.059, -0.04, 0.076, 0.3, 0.617, hair)
            head(0.341 * s, -0.068, 0.019, 0.078, 0.13, 0.115, skin)
            head(0.167 * s, -0.043, 0.31, 0.146, 0.083, 0.024, "fff2de")
            head(0.139 * s, -0.045, 0.329, 0.069, 0.086, 0.023, "1d2030")
            head(0.141 * s, -0.066, 0.344, 0.059, 0.038, 0.012, cloth)
            head(0.168 * s, 0.028, 0.327, 0.16, 0.035, 0.034, hair * 0.68)
        head(0, -0.212, 0.308, 0.136, 0.018 + 0.073 * mouth, 0.028, "612e29")
        head(0, -0.131, 0.316, 0.076, 0.048, 0.055, skin * 0.9)
        if hero % 3 == 1:
            head(0, 0.176, 0, 0.726, 0.093, 0.736, trim)
        if hero % 3 == 2:
            head(0, 0.33, 0, 0.74, 0.166, 0.74, steel)
            head(0, 0.233, 0.36, 0.754, 0.072, 0.069, trim)
        # Test oriented box extrema along world axes. Reject penetration before the frame reaches the encoder.
        body = np.array(self.list[first_body:])
        radius = np.abs(body[:, 3:12].reshape(-1, 3, 3)).sum(axis=1)
        feet = body[:8, 1] - radius[:8, 1]
        bottom = (body[:, 1] - radius[:, 1]).min()
        if abs(feet.min() - jump) > 0.0001 or bottom < -0.0001:
            raise ValueError(f"Ground contact violation at {t:.3f}: {bottom:.4f}")
        if (abs(body[:, 0]) + radius[:, 0]).max() > 2.45:
            raise ValueError(f"Actor exceeded clear lane at {t:.3f}")
        for j, (x, y, b) in enumerate(self.spark):
            size = 0.012 + j % 4 * 0.008
            B(
                (x + 0.22 * sin(t + j), (y + t * 0.36) % 3.4, z + b),
                (size, size, size),
                "fff89c" if self.i not in (1, 4) else "fffaff",
                -1,
            )
        # camera follows hero, independent of face orientation
        c = self.cam
        theta = [
            0.36 + 0.09 * sin(2 * t),
            0.96 * sin(u * pi * 1.5 - 0.6),
            0.46,
            -0.12 + 0.3 * sin(t * 2),
            0.58 - 0.41 * u,
        ][c]
        dist = [3.42, 3.9, 3.48, 2.18, 5.1][c] + 0.11 * cos(t * 3.4)
        dist *= 1.19 if portrait else 1
        center = np.array(
            [
                -0.13 if not portrait else -0.05,
                [1.07, 1.04, 0.94, 1.43, 1.19][c] + jump * 0.75,
                z,
            ]
        )
        eye = center + np.array(
            [
                sin(theta) * dist,
                [-0.20, 0.7, -0.36, 0.17, 1.16][c] + 0.08 * sin(3 * t),
                cos(theta) * dist,
            ]
        )
        look = center - eye
        look /= np.linalg.norm(look)
        right = np.cross(look, [0, 1, 0])
        right /= np.linalg.norm(right)
        up = np.cross(right, look)
        cam = np.array([*eye, *right, *up, *look, *np.ravel(self.sky), 1.26], dtype="f")
        return cam, np.vstack([self.base, np.array(self.list, dtype="f")])
