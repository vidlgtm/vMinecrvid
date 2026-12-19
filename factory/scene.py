from math import sin, cos, pi, sqrt
import numpy as np, random
from functools import lru_cache
from catalog import worlds, actions, cameras, CAMERAS, ACTION_CTX
from motions import MOTIONS
from appearance import template, decorate
import props as propmod
import creatures as cr
from contract import resolve_cameras
from colorsys import rgb_to_hsv, hsv_to_rgb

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


def palette_for(i):
    """Worlds 0-9 keep their hand-set palettes; 10-29 rotate the hue of a base palette."""
    if i < 10:
        return palettes[i]
    rot = (0.17 + 0.11 * (i - 10)) % 1.0
    gain = 0.82 + 0.05 * ((i * 7) % 6)
    out = []
    for c in palettes[i % 10].split():
        r, g, b = [int(c[k : k + 2], 16) / 255 for k in (0, 2, 4)]
        h, sat, v = rgb_to_hsv(r, g, b)
        r, g, b = hsv_to_rgb((h + rot) % 1.0, min(1, sat * 1.05), min(1, v * gain + 0.04))
        out.append("%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255)))
    return " ".join(out)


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
HERO_H = 2.2  # nominal standing hero height (census re-measures it)


class Stage:
    def __init__(self, s):
        self.s = s
        self.i = i = worlds.index(s["world"])
        self.a = actions.index(s["action"])
        self.cam = cameras.index(resolve_cameras([s])[0]["camera"])
        self.list = []
        self.r = r = random.Random(i + 333)
        sky, fog, sun, g, l, h, path, stone, roof = map(color, palette_for(i).split())
        i0, i = i, i % 10  # i0 = world number (0-29), i = structural style (0-9)
        self.lv, self.occ = {}, set()
        self.cr_key = None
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
            y = 2.7 + 1.7 * sin(x * 0.46 + i0) + r.random() * 2
            for j in range(3):
                B(
                    (x, y * 0.5 - j * 2, -30 + j * 3),
                    (2, y + 2, 5),
                    stone * (0.8 + j * 0.09),
                    0.23,
                )
        # Clear runway |x|<2.5 for all shots
        for z in range(-24, 15):
            for x in range(-23, 19):
                if abs(x) > 5 and z > -11:  # flat meadow |x|<=5 for creatures
                    level = max(
                        0, int((abs(x) - 5) * 0.37 + 0.55 * sin(z * 0.8 + x * 0.3))
                    )
                else:
                    level = 0
                if z < -11:
                    level = max(0, int((-z - 11) * 0.145))
                self.lv[(x, z)] = level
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
                    abs(x) >= 6
                    and z > -10
                    and r.random() < 0.115
                    and not (x > 0 and z > 0)
                ):
                    ht = r.randint(2, 4)
                    self.occ.add((x, z))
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
        pr = random.Random(i0 * 91 + 7)
        spots = [(x, z) for x in list(range(-21, -8)) + list(range(9, 17)) for z in range(-9, 13)]
        pr.shuffle(spots)
        placed = []
        for x, z in spots:
            if len(placed) >= 12:
                break
            if any(abs(x - a) < 5 and abs(z - b) < 5 for a, b in placed) or any(
                abs(x - a) <= 2 and abs(z - b) <= 2 for a, b in self.occ
            ):
                continue
            kind, var = pr.choice(propmod.prop_kinds), pr.choice(propmod.prop_variants)
            propmod.build(B, kind, var, x, self.lv.get((x, z), 0), z, (stone, color("7a5a3a"), roof, h))
            placed.append((x, z))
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
        tp = template(hero)
        mo = MOTIONS.get(actions[a])
        speed = self.speed
        z = self.hero_z(t, duration)
        phase = t * 10 + 0.85
        jump = 0
        turn = 0
        attack = 0.23 * sin(t * 5)
        lift = 0.65
        big = a in (5, 8)
        if mo is None:
            walk = sin(phase)
            q = (t + 0.05) % 1.55
            leap = max(0, 1 - ((q - 0.63) / 0.51) ** 2)
            stride = 1.0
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
            if a == 0:  # Sword rush: weapon forward, hard cuts
                lift = 0.95
                attack = 0.45 * sin(t * 6)
            if a == 9:  # Sprint: longer stride, faster cadence, arm tucked
                stride = 1.35
                walk = sin(phase * 1.35)
                lift = 0.2
                attack = 0.05 * sin(t * 4)
        else:  # parametric motions (motions.py)
            stride = mo["stride"]
            walk = sin(phase * mo["cad"]) if speed else 0.14 * sin(t * 5)
            q = (t * mo["jf"] + 0.05) % 1.55
            leap = max(0, 1 - ((q - 0.63) / 0.51) ** 2)
            jump = leap * mo["jh"]
            turn = mo["ta"] * sin(t * mo["tf"]) + (leap * 0.55 if mo["jh"] else 0)
            turn += mo["spin"] * pi * (u * 2 - sin(4 * pi * u) / (4 * pi))
            lift = min(2.8, max(0.05, mo["lift0"] + mo["la"] * sin(t * mo["lf"]) + leap * mo["ll"]))
            attack = mo["a0"] + mo["aa"] * sin(t * mo["af"])
            big = mo["big"]
        R = yaw(turn - 0.19 + 0.09 * walk)
        ang = 0.65 * walk * stride
        foot = 0.74 * cos(ang) + 0.18 * abs(sin(ang))
        root = np.array([0, foot + jump, z])
        first_body = len(self.list)
        k = hero // 200  # colour set; geometry comes from the template (hero % 200)
        skin = color(["e7a06c", "ab6443", "ffd09a", "cc8059", "fbb882"][k % 5])
        hair = color(
            ["46271d", "221c2b", "d79a50", "3a2020", "5c3021", "ded2bd", "16243a"][k // 5 % 7]
        )
        cloth = color(
            ["247579", "693e96", "2673ab", "cd6830", "254e68", "6e3238",
             "46554d", "a94432", "35558b", "434552", "50643f", "224754"][(k * 5 + k // 12) % 12]
        )
        trim = color(["ffb638", "6cffff", "e8ebff", "ff6544", "c2fe60"][k // 4 % 5])
        dark = "202033"
        steel = "758899"
        scarf = ["e33122", "e4b022", "563abb", "197cad", "28946a"][k // 3 % 5]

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
                if big:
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
        decorate(tp, part, head, cloth, trim, steel, hair, scarf, sin(t * 3))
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
                "fff89c" if self.i % 10 not in (1, 4) else "fffaff",
                -1,
            )
        self.last = dict(hero=body, creatures=self.creatures(t, duration, B), jump=jump, z=z, lift=lift)
        cam = self.camera(t, u, jump, z, lift, w_portrait=portrait)
        return cam, np.vstack([self.base, np.array(self.list, dtype="f")])

    # ------------------------------------------------------------ helpers
    @property
    def speed(self):
        mo = MOTIONS.get(actions[self.a])
        return mo["v"] if mo else [2, 2, 0, 1.9, 0, 0, 2.35, 0, 0, 2.5][self.a]

    def hero_z(self, t, duration):
        sp = self.speed
        return sp * (t - duration) * min(1, 3.2 / (duration * max(0.01, abs(sp))))

    def creatures(self, t, duration, B):
        key = (round(duration, 4), self.a, self.s["hero"])
        if self.cr_key != key:
            ctx = ACTION_CTX[actions[self.a]]
            rng = random.Random(self.i * 1009 + self.a * 17 + self.s["hero"])
            hp = lambda tt: (0.0, self.hero_z(tt, duration))
            self.tracks = []
            for n, kind, side in cr.choose(self.i, ctx, self.s["hero"]):
                self.tracks.append(cr.Track(cr.SPECIES[n], kind, side, rng, hp, duration, tuple(self.tracks)))
            self.cr_key = key
        info = []
        for tr in self.tracks:
            x, zz, h, ph, sp, look, graze, att, hop = tr.at(t)
            parts, feet = cr.build(tr.spec, (x, zz), h, ph, sp, t, look, graze, att, hop)
            lo, hi = cr.part_aabb(parts)
            dy = -lo[:, 1].min() + (hop if tr.spec["plan"] == "blob" else 0.0)
            if tr.spec["plan"] == "hopper":
                dy = -(lo[:, 1].min() - hop)
            for c, size, col, tex, R in parts:
                B((c[0], c[1] + dy, c[2]), size, col, tex, R)
            lo[:, 1] += dy
            hi[:, 1] += dy
            info.append(dict(name=tr.name, kind=tr.kind, lo=lo, hi=hi, feet=[f + np.array([0, dy, 0, 0]) for f in feet],
                             pos=(x, zz), heading=h, speed=sp, hop=hop, side=tr.side, plan=tr.spec["plan"]))
        return info

    def camera(self, t, u, jump, z, lift=0.65, w_portrait=False):
        name = cameras[self.cam]
        size, ratio = CAMERAS[name]
        if name == "Push in":
            ratio = 0.45 + 0.17 * u
        if w_portrait and size == "close":
            ratio *= 0.8
        depth = HERO_H * 1.26 / ratio
        raised = max(0.0, lift - 1.1) if size != "close" else 0.0  # arm overhead: pull back and tilt up
        depth *= 1 + 0.12 * raised
        elev, theta, focus = {
            "Tracking": (0.07, 0.36 + 0.09 * sin(2 * t), 0.50),
            "Orbit": (0.20, 0.96 * sin(u * pi * 1.5 - 0.6), 0.50),
            "Low angle": (-0.17, 0.46, 0.50),
            "Close up": (0.04, 0.95 + 0.12 * sin(t * 2), 0.80),
            "Wide": (0.14, 0.9 - 0.35 * u, 0.48),
            "Vista": (0.34, -1.15 + 0.3 * u, 0.47),
            "Drone": (0.46, 1.1 - 0.5 * u, 0.46),
            "Chase": (0.2, pi - 0.28 + 0.1 * sin(t * 2), 0.52),
            "Face close": (-0.02, 0.75 + 0.15 * sin(t * 1.5), 0.88),
            "Push in": (0.08, 0.5 - 0.3 * u, 0.50),
        }[name]
        center = np.array([0.0, focus * HERO_H + jump + 0.5 * raised, z])
        dist = depth + 0.05 * cos(t * 3.4)
        eye = center + dist * np.array([sin(theta) * cos(elev), sin(elev), cos(theta) * cos(elev)])
        look = center - eye
        look /= np.linalg.norm(look)
        right = np.cross(look, [0, 1, 0])
        right /= np.linalg.norm(right)
        up = np.cross(right, look)
        return np.array([*eye, *right, *up, *look, *np.ravel(self.sky), 1.26], dtype="f")
