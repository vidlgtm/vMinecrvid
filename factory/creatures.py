"""Living animals and hostile creatures (SPEC S17, S6, S8).

Every species is generated from a parameter table: no images, no game assets.
Each creature runs a small behaviour simulation (idle, wander, look, approach,
flee, chase, strike) against the hero's path. Legs are driven by the distance
travelled, so a planted foot does not slide on straight paths. The lowest body
part is always placed exactly on the ground (no penetration, no hovering).
"""

from math import sin, cos, pi, atan2, sqrt, hypot
import random
import numpy as np
from catalog import animals, creatures, climates, worlds

I3 = np.eye(3)
ZONE_X = (2.8, 5.2)  # |x| band where the ground is flat and the hero's lane is clear
ZONE_Z = (-8.0, 4.0)


def hexc(s):
    return np.array([int(s[i : i + 2], 16) for i in (0, 2, 4)], dtype=float)


def yaw(a):
    return np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]])


def pitch(a):
    return np.array([[1, 0, 0], [0, cos(a), -sin(a)], [0, sin(a), cos(a)]])


def align_down(d):
    """Rotation R with R @ (0,-1,0) == unit vector d."""
    d = d / np.linalg.norm(d)
    v = np.array([0.0, -1.0, 0.0])
    c = float(v @ d)
    if c < -0.9999:
        return np.diag([1.0, -1.0, -1.0])
    k = np.cross(v, d)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return I3 + K + K @ K / (1 + c)


# name: plan, body(w,h,l), leg length, head(w,h,l), main, accent, ears, tail, walk, run, habitats, pattern
def _sp(name, plan, body, leg, head, main, accent, ears, tail, walk, run, hab, pattern="none", hostile=False, arms=False):
    return dict(name=name, plan=plan, body=body, leg=leg, head=head, main=hexc(main), accent=hexc(accent),
                ears=ears, tail=tail, walk=walk, run=run, hab=hab.split(), pattern=pattern, hostile=hostile,
                arms=arms, belly=hexc(main) * 0.55 + 90)


SPECIES = {
    "Fox": _sp("Fox", "quad", (.30, .28, .62), .26, (.26, .24, .30), "eb6726", "171523", "point", .5, 1.0, 3.2, "grass snow desert"),
    "Rabbit": _sp("Rabbit", "hopper", (.26, .26, .42), .18, (.2, .2, .22), "e8e5e1", "a0627a", "long", .12, 1.1, 2.8, "grass snow desert coast"),
    "Deer": _sp("Deer", "quad", (.42, .46, .95), .85, (.24, .28, .42), "a9733f", "f2e6d0", "point", .3, 1.2, 4.6, "grass snow", "spot"),
    "Wolf": _sp("Wolf", "quad", (.36, .38, .86), .52, (.28, .28, .42), "7d8187", "e8d34a", "point", .6, 1.3, 4.2, "snow grass fire", "none"),
    "Boar": _sp("Boar", "quad", (.50, .46, .82), .36, (.34, .34, .40), "5a4331", "f3ecd0", "round", .2, 1.0, 3.6, "grass desert fire"),
    "Sheep": _sp("Sheep", "quad", (.56, .52, .72), .38, (.24, .26, .30), "f2efe6", "2b2625", "round", .12, .8, 2.4, "grass snow coast"),
    "Goat": _sp("Goat", "quad", (.34, .40, .74), .50, (.22, .26, .34), "cdc3b0", "6b4a2d", "horn", .2, 1.0, 3.8, "snow desert fire"),
    "Cow": _sp("Cow", "quad", (.62, .64, 1.10), .52, (.38, .38, .44), "f5f2ee", "2a2623", "round", .5, .8, 2.2, "grass coast", "spot"),
    "Pony": _sp("Pony", "quad", (.46, .56, 1.15), .85, (.28, .34, .50), "8c5a34", "f4ebdc", "point", .75, 1.4, 5.0, "grass desert coast"),
    "Cat": _sp("Cat", "quad", (.22, .22, .50), .22, (.22, .2, .24), "d4a05a", "7ee06e", "point", .6, 1.0, 4.0, "grass snow coast desert", "stripe"),
    "Dog": _sp("Dog", "quad", (.30, .32, .66), .40, (.26, .26, .34), "b98a55", "1c1a19", "round", .5, 1.2, 4.2, "grass coast fire"),
    "Snow Bear": _sp("Snow Bear", "quad", (.75, .72, 1.15), .52, (.44, .42, .50), "f1f4f6", "1c1a19", "round", .12, .9, 3.4, "snow"),
    "Raccoon": _sp("Raccoon", "quad", (.32, .30, .58), .22, (.28, .24, .30), "8a8d93", "1c1a19", "round", .5, .8, 2.8, "grass coast", "stripe"),
    "Badger": _sp("Badger", "quad", (.38, .30, .64), .22, (.28, .24, .34), "55555b", "f3f3f3", "round", .22, .7, 2.6, "grass desert snow", "stripe"),
    "Squirrel": _sp("Squirrel", "hopper", (.18, .20, .34), .14, (.16, .16, .18), "b4642a", "171015", "point", .5, .9, 3.0, "grass fire coast"),
    "Frog": _sp("Frog", "hopper", (.30, .18, .34), .13, (.28, .16, .20), "58a83a", "f4e84a", "none", .0, .7, 2.2, "grass coast fire", "spot"),
    "Hen": _sp("Hen", "bird", (.26, .30, .40), .22, (.14, .18, .16), "f3efe2", "e0382c", "comb", .18, .8, 2.8, "grass desert"),
    "Duck": _sp("Duck", "bird", (.28, .26, .44), .16, (.16, .18, .22), "8d6b3a", "f0b02c", "none", .12, .6, 2.2, "coast grass snow"),
    "Crane": _sp("Crane", "bird", (.24, .34, .52), .8, (.12, .14, .32), "eceff2", "e0382c", "none", .3, 1.0, 3.6, "coast grass desert"),
    "Owl": _sp("Owl", "bird", (.28, .34, .26), .2, (.28, .26, .20), "8a7556", "f4d03a", "point", .1, .5, 2.4, "snow fire grass"),
    "Penguin": _sp("Penguin", "bird", (.34, .56, .28), .16, (.22, .22, .24), "22252c", "f2a32c", "none", .1, .6, 2.0, "snow coast"),
    "Turtle": _sp("Turtle", "quad", (.52, .22, .66), .12, (.18, .16, .22), "4f7a3c", "d8c870", "none", .1, .25, .6, "coast desert grass"),
    "Lizard": _sp("Lizard", "crawler", (.20, .12, .60), .14, (.18, .12, .26), "8aa63a", "f4c430", "none", .6, .9, 3.6, "desert fire coast", "stripe"),
    "Llama": _sp("Llama", "quad", (.40, .55, .80), .90, (.20, .30, .30), "d9c8a4", "4a3b2a", "point", .2, .8, 3.8, "desert snow grass"),
    "Mouse": _sp("Mouse", "quad", (.12, .12, .24), .08, (.12, .11, .16), "9c9c9c", "e69aa0", "round", .3, .6, 2.4, "grass snow desert coast fire"),
    # hostile creatures (original designs)
    "Moss Husk": _sp("Moss Husk", "biped", (.60, .86, .34), .80, (.46, .46, .44), "4d7a3a", "d6ff5a", "none", .0, .9, 2.6, "grass coast", hostile=True, arms=True),
    "Bone Stalker": _sp("Bone Stalker", "biped", (.46, .84, .28), .92, (.42, .42, .42), "d7d3c4", "10131a", "none", .0, 1.3, 3.2, "grass desert snow fire", "stripe", True, True),
    "Cinder Crawler": _sp("Cinder Crawler", "crawler", (.55, .30, .90), .35, (.38, .26, .36), "4a2a2a", "ff7a1a", "horn", .5, 1.1, 3.8, "fire desert", hostile=True),
    "Gel Cube": _sp("Gel Cube", "blob", (.80, .80, .80), .0, (.0, .0, .0), "4fd18a", "1b3d2b", "none", .0, .9, 2.4, "grass coast fire snow desert", hostile=True),
    "Ice Brute": _sp("Ice Brute", "biped", (.96, 1.10, .60), 1.00, (.60, .56, .54), "a9d8ee", "2a6aa8", "horn", .0, .8, 2.2, "snow", hostile=True, arms=True),
    "Dune Scorpion": _sp("Dune Scorpion", "crawler", (.50, .24, .80), .34, (.30, .20, .30), "c89a52", "7a3a1a", "none", 1.0, 1.0, 3.6, "desert", hostile=True),
    "Ember Hound": _sp("Ember Hound", "quad", (.44, .46, .96), .62, (.34, .34, .50), "3a2222", "ff9a1f", "point", .7, 1.4, 5.0, "fire desert", "stripe", True),
    "Thorn Beast": _sp("Thorn Beast", "quad", (.62, .56, 1.0), .52, (.38, .38, .46), "5a6a3a", "e8e0a0", "horn", .4, 1.0, 3.6, "grass coast", "spot", True),
    "Crystal Golem": _sp("Crystal Golem", "biped", (1.00, 1.20, .66), 1.05, (.58, .54, .54), "7ac8e8", "e0f8ff", "none", .0, .7, 2.0, "snow coast fire desert grass", hostile=True, arms=True),
    "Shade Spider": _sp("Shade Spider", "crawler", (.46, .30, .56), .55, (.30, .24, .26), "2a2038", "c0309a", "none", .0, 1.4, 4.2, "grass fire snow coast desert", hostile=True),
    "Storm Raptor": _sp("Storm Raptor", "biped", (.46, .70, .96), .90, (.30, .30, .48), "5a6a8a", "ffe84a", "point", 1.0, 1.5, 5.2, "coast desert grass", "stripe", True),
    "Bog Lurker": _sp("Bog Lurker", "quad", (.70, .34, 1.1), .22, (.42, .28, .52), "3a4a30", "d0e050", "none", .7, .9, 2.8, "coast grass", "spot", True),
    "Iron Sentinel": _sp("Iron Sentinel", "biped", (.74, 1.10, .50), 1.10, (.52, .52, .50), "8c949c", "ff4a2a", "none", .0, .8, 2.4, "fire snow desert grass coast", hostile=True, arms=True),
    "Fang Boar": _sp("Fang Boar", "quad", (.72, .66, 1.12), .50, (.46, .44, .56), "4a2f3a", "f6f0d6", "horn", .3, 1.1, 4.4, "grass fire desert snow", hostile=True),
    "Ash Hulk": _sp("Ash Hulk", "biped", (1.10, 1.30, .70), 1.00, (.62, .56, .58), "55504c", "ff5a1a", "none", .0, .7, 1.9, "fire desert", hostile=True, arms=True),
}
assert [*animals, *creatures] == list(SPECIES)


def gait(spec):
    """Fixed stride half-length and duty factor per species: cadence follows speed, so planted feet stay planted."""
    L = spec["leg"]
    A = min(0.8 * L, 0.42, max(0.28 * max(L, 0.3), 0.06 * spec["run"]) * (0.7 if spec["plan"] == "bird" else 1.0))
    return A, 0.6


def speeds(spec):
    """(walk, run) in m/s, capped so the leg cadence stays under about 6 cycles per second."""
    A, duty = gait(spec)
    if spec["plan"] in ("hopper", "blob"):
        return spec["walk"], spec["run"]
    run = min(spec["run"], 20 * A)
    return min(spec["walk"], 0.6 * run), run


def gait_leg(p, A, L, duty, lift_h):
    """Foot offset (forward, up) for gait phase p in [0,1): linear stance, eased swing."""
    p %= 1.0
    if p < duty:
        return A * (1 - 2 * p / duty), 0.0
    s = (p - duty) / (1 - duty)
    return -A + 2 * A * (0.5 - 0.5 * cos(pi * s)), lift_h * sin(pi * s)


def build(spec, pos, heading, phase, speed, t, look=0.0, graze=0.0, attack=0.0, hop=0.0):
    """Return (parts, feet). parts: (centre, size, colour, tex, R) in world space with y still unshifted."""
    plan = spec["plan"]
    bw, bh, bl = spec["body"]
    L = spec["leg"]
    hw, hh, hl = spec["head"]
    main, belly, acc = spec["main"], spec["belly"], spec["accent"]
    Rb = yaw(heading)
    moving = min(1.0, speed / 0.25)  # blend legs to neutral when standing
    vw, vr = spec["walk"], spec["run"]
    A, duty = gait(spec)
    parts, feet = [], []
    base = np.array([pos[0], 0.0, pos[1]])

    def add(local, size, col, tex=0.16, R=I3):
        parts.append((base + Rb @ np.asarray(local, float), np.asarray(size, float), np.asarray(col, float), tex, Rb @ R))

    def leg(hip, side, ph, out=0.0, th=None, color=None):
        xr, lift = gait_leg(ph, A, L, duty, 0.25 * L + 0.03)
        xr *= moving
        lift *= moving
        out_v = out
        drop = sqrt(max(L * L - xr * xr - out_v * out_v, (0.3 * L) ** 2))
        foot = np.array([side * out_v, -drop + lift, xr])
        ln = np.linalg.norm(foot)
        th = th or max(0.05, min(0.14, L * 0.3))
        R = align_down(foot)
        centre = np.asarray(hip) + foot / 2
        add(centre, (th, ln, th), color if color is not None else main * 0.8, 0.12, R)
        end = base + Rb @ (np.asarray(hip) + foot)
        feet.append(np.r_[end, 1.0 if (ph % 1.0) < duty and moving > 0.99 else 0.0])

    hop_y = hop
    if plan in ("quad", "crawler", "hopper", "bird", "biped"):
        pass
    if plan == "quad":
        hy = L
        cy = hy + bh / 2
        add((0, cy, 0), (bw, bh, bl), main, 0.2)
        add((0, cy - bh * 0.28, 0.02), (bw * 1.02, bh * 0.46, bl * 0.96), belly, 0.12)
        for i, (sx, sz) in enumerate([(-1, 1), (1, 1), (-1, -1), (1, -1)]):
            ph = phase + (0.0 if (sx * sz) > 0 else 0.5)
            leg((sx * bw * 0.36, hy, sz * bl * 0.36), sx, ph, 0.0, None, main * 0.78 if i % 2 else main * 0.7)
        neck = np.array([0, cy + bh * 0.25, bl * 0.5])
        hy_c = neck + np.array([0, hh * 0.35 - 0.04 - graze * hh, hl * 0.35 + graze * 0.1])
        Rh = yaw(look) @ pitch(0.35 * graze)
        _head(add, spec, hy_c, Rh, neck)
        _tail(add, spec, (0, cy + bh * 0.2, -bl / 2), t)
        _pattern(add, spec, cy, bw, bh, bl)
    elif plan == "hopper":
        hy = L
        cy = hy + bh / 2 + hop_y
        add((0, cy, 0), (bw, bh, bl), main, 0.2)
        add((0, cy - bh * 0.25, 0.02), (bw * 1.02, bh * 0.45, bl * 0.96), belly, 0.12)
        air = hop_y > 1e-4
        for sx in (-1, 1):
            xr = (-0.55 * A if air else 0.0)
            foot = np.array([sx * 0.03, -L * 0.9 + (0.4 * L if air else 0.0), xr - 0.2 * L])
            hip = np.array([sx * bw * 0.4, hy + hop_y, -bl * 0.25])
            add(hip + foot / 2, (0.09, np.linalg.norm(foot), 0.09), main * 0.8, 0.12, align_down(foot))
            feet.append(np.r_[base + Rb @ (hip + foot), 0.0])
            fp = np.array([sx * 0.03, -L * 0.7, 0.18])
            hip2 = np.array([sx * bw * 0.4, hy + hop_y, bl * 0.28])
            add(hip2 + fp / 2, (0.07, np.linalg.norm(fp), 0.07), main * 0.7, 0.12, align_down(fp))
        neck = np.array([0, cy + bh * 0.2, bl * 0.45])
        _head(add, spec, neck + np.array([0, hh * 0.2, hl * 0.35]), yaw(look), neck)
        _tail(add, spec, (0, cy + bh * 0.1, -bl / 2), t)
    elif plan == "bird":
        hy = L
        cy = hy + bh / 2 + 0.02
        tilt = pitch(-0.25 if bh > bw * 1.3 else 0.0)
        add((0, cy, 0), (bw, bh, bl), main, 0.2, tilt)
        add((0, cy - bh * 0.2, 0.04), (bw * 0.9, bh * 0.55, bl * 0.8), belly, 0.12, tilt)
        for i, sx in enumerate((-1, 1)):
            leg((sx * bw * 0.22, hy, 0.0), sx, phase + 0.5 * i, 0.0, 0.05, acc * 0.9)
            flap = 0.0 if speed < vr * 0.8 else 0.5 * sin(t * 24)
            wing = Rb.T @ Rb  # identity
            add((sx * (bw / 2 + 0.02), cy + 0.02, -0.02), (0.04, bh * 0.6, bl * 0.7), main * 0.85, 0.14,
                np.array([[cos(flap * sx), -sin(flap * sx), 0], [sin(flap * sx), cos(flap * sx), 0], [0, 0, 1]]))
        bob = 0.04 * sin(phase * 2 * pi) * moving
        long_neck = L > 0.5
        neck = np.array([0, cy + bh * 0.35, bl * 0.35 + bob])
        if long_neck:
            add(neck + np.array([0, 0.2, 0.05]), (0.07, 0.45, 0.07), main, 0.1)
            neck = neck + np.array([0, 0.45, 0.08])
        _head(add, spec, neck + np.array([0, hh * 0.35, hl * 0.3]), yaw(look), neck)
        add((0, cy, -bl / 2 - 0.05), (bw * 0.6, 0.08, 0.2), main * 0.7, 0.1, pitch(0.35))
    elif plan == "biped":
        hy = L
        cy = hy + bh / 2
        sway = 0.04 * sin(phase * 2 * pi) * moving
        add((0, cy, 0), (bw, bh, bl), main, 0.22, yaw(sway))
        add((0, cy + bh * 0.25, bl * 0.505), (bw * 0.6, bh * 0.3, 0.02), belly, 0.1)
        for i, sx in enumerate((-1, 1)):
            leg((sx * bw * 0.26, hy, 0.0), sx, phase + 0.5 * i, 0.0, bw * 0.32, main * 0.75)
        if spec["arms"]:
            for i, sx in enumerate((-1, 1)):
                swing = -0.9 * (1 if i else -1) * (A / 0.4) * sin(phase * 2 * pi) * moving
                fwd = -1.35 + attack * (0.9 * sin(t * 14 + i * pi)) + 0.15
                ang = fwd if (spec["hostile"] and (attack > 0.01 or moving > 0.5)) else swing
                aL = max(0.5, bh * 0.85)
                d = np.array([0.0, -cos(ang) * aL, sin(ang) * -aL])
                sh = np.array([sx * (bw / 2 + 0.1), cy + bh * 0.35, 0])
                add(sh + d / 2, (bw * 0.3, np.linalg.norm(d), bw * 0.3), main * 0.82, 0.18, align_down(d))
        else:
            for i, sx in enumerate((-1, 1)):
                add((sx * (bw / 2 + 0.03), cy + bh * 0.1, 0), (0.07, bh * 0.6, bl * 0.5), main * 0.85, 0.14)
        neck = np.array([0, cy + bh / 2, bl * 0.2])
        _head(add, spec, neck + np.array([0, hh / 2, hl * 0.15 + (0.05 if attack > 0.01 else 0)]), yaw(look), neck)
        _tail(add, spec, (0, cy - bh * 0.1, -bl / 2), t)
    elif plan == "crawler":
        hy = L
        cy = hy + bh / 2
        add((0, cy, 0), (bw, bh, bl), main, 0.2)
        n = 3 if spec["name"] in ("Lizard", "Cinder Crawler") else 4
        if spec["name"] == "Lizard":
            n = 2
        for j in range(n):
            z = (j - (n - 1) / 2) * bl * 0.9 / max(n - 1, 1) if n > 1 else 0
            for sx in (-1, 1):
                ph = phase + (0.0 if (j + (sx > 0)) % 2 == 0 else 0.5)
                leg((sx * bw / 2, hy, z), sx, ph, 0.28 + 0.2 * L, 0.06, main * 0.7)
        neck = np.array([0, cy + bh * 0.1, bl * 0.5])
        _head(add, spec, neck + np.array([0, 0.0, hl * 0.4]), yaw(look), neck)
        if spec["name"] in ("Dune Scorpion",):
            for j in range(4):
                add((0, cy + 0.1 + j * 0.13 * (1 if j < 3 else 0.6), -bl / 2 - 0.05 - 0.04 * j), (0.1, 0.16, 0.1), main * 0.85, 0.14)
            add((0, cy + 0.55, -bl / 2 + 0.0), (0.12, 0.12, 0.2), acc, -0.1)
        else:
            _tail(add, spec, (0, cy, -bl / 2), t)
    elif plan == "blob":
        sq = 0.18 * sin(t * 9) * moving + (0.0 if hop_y < 1e-4 else -0.12)
        sy = bh * (1 + sq)
        sxz = bw * (1 - sq * 0.5)
        add((0, sy / 2 + hop_y, 0), (sxz, sy, sxz), main, 0.12)
        add((0, sy / 2 + hop_y, 0), (sxz * 0.5, sy * 0.5, sxz * 0.5), acc, -0.1)
        for sx in (-1, 1):
            add((sx * sxz * 0.22, sy * 0.6 + hop_y, sxz * 0.505), (0.12, 0.12, 0.02), (20, 40, 30), -1)
        feet.append(np.r_[base, 0.0])
    return parts, feet


def _head(add, spec, c, Rh, neck):
    hw, hh, hl = spec["head"]
    if hw <= 0:
        return
    main, acc = spec["main"], spec["accent"]
    c = np.asarray(c)
    neck = np.asarray(neck)
    rel = c - neck
    cc = neck + Rh @ rel
    add(cc, (hw, hh, hl), main * 1.05, 0.18, Rh)
    add(cc + Rh @ np.array([0, -hh * 0.12, hl * 0.5 + 0.03]), (hw * 0.62, hh * 0.45, hl * 0.28), spec["belly"], 0.1, Rh)
    for sx in (-1, 1):
        add(cc + Rh @ np.array([sx * hw * 0.28, hh * 0.15, hl * 0.5 + 0.005]), (hw * 0.18, hh * 0.16, 0.02), acc, -1, Rh)
        e = spec["ears"]
        if e == "point":
            add(cc + Rh @ np.array([sx * hw * 0.32, hh * 0.62, -hl * 0.1]), (hw * 0.24, hh * 0.5, 0.05), main, 0.1, Rh)
        elif e == "long":
            add(cc + Rh @ np.array([sx * hw * 0.25, hh * 1.15, -hl * 0.1]), (hw * 0.2, hh * 1.2, 0.05), main, 0.1, Rh)
        elif e == "round":
            add(cc + Rh @ np.array([sx * hw * 0.42, hh * 0.55, -hl * 0.15]), (hw * 0.24, hh * 0.24, 0.06), main * 0.85, 0.1, Rh)
        elif e == "horn":
            add(cc + Rh @ np.array([sx * hw * 0.4, hh * 0.7, 0.0]), (hw * 0.14, hh * 0.7, hw * 0.14), acc, 0.05, Rh @ yaw(0) @ pitch(0.0))
    if spec["ears"] == "comb":
        add(cc + Rh @ np.array([0, hh * 0.6, 0.0]), (0.04, hh * 0.35, hl * 0.6), acc, 0.1, Rh)


def _tail(add, spec, at, t):
    n = spec["tail"]
    if n <= 0.01:
        return
    sw = 0.25 * sin(t * 6)
    add((at[0], at[1] + n * 0.18, at[2] - n * 0.4), (0.09 + n * 0.1, 0.09 + n * 0.1, n), spec["main"] * 0.9, 0.12, yaw(sw) @ pitch(0.42))


def _pattern(add, spec, cy, bw, bh, bl):
    p = spec["pattern"]
    if p == "stripe":
        for j in range(4):
            add((0, cy + bh * 0.5 + 0.005, (j - 1.5) * bl * 0.2), (bw * 1.01, 0.02, bl * 0.07), spec["accent"] * 0.8, 0.1)
    elif p == "spot":
        for j in range(5):
            add(((j % 2) * 0.5 * bw - bw * 0.25, cy + bh * 0.5 + 0.005, (j - 2) * bl * 0.2), (bw * 0.25, 0.02, bl * 0.12), spec["accent"], 0.1)


def extents(parts):
    c = np.array([p[0] for p in parts])
    r = np.array([np.abs(p[4] * (p[1] / 2)[None, :]).sum(axis=1) if False else np.abs(p[4] * (p[1] / 2)[None, :]).sum(axis=1) for p in parts])
    return c, r


def part_aabb(parts):
    c = np.array([p[0] for p in parts])
    r = np.array([np.abs(p[4] * (p[1] / 2)[None, :]).sum(axis=1) for p in parts])
    return c - r, c + r


# ---------------------------------------------------------------- behaviours


_rad = {}


def radius(spec):
    """Circle (about the creature centre) that covers every part in any heading, plus a swing margin."""
    r = _rad.get(spec["name"])
    if r is None:
        parts, _ = build(spec, (0, 0), 0.0, 0.0, 0.0, 0.0, attack=1.0)
        lo, hi = part_aabb(parts)
        r = _rad[spec["name"]] = float(
            np.hypot(np.maximum(abs(lo[:, 0]), abs(hi[:, 0])), np.maximum(abs(lo[:, 2]), abs(hi[:, 2]))).max()
        ) + 0.15
    return r


class Track:
    """Pre-simulated path of one creature during a shot (60 Hz)."""

    DT = 1 / 60

    def __init__(self, spec, kind, side, rng, hero_pos, dur, others=()):
        self.spec, self.kind, self.side = spec, kind, side
        self.rad = radius(spec)
        xmin = 2.55 + self.rad
        self.name = spec["name"]
        n = int((dur + 0.5) / self.DT) + 2
        hostile = spec["hostile"]
        vw_, vr_ = speeds(spec)
        h0 = hero_pos(0.0)
        if kind == "chase":
            x, z = side * rng.uniform(3.0, 3.6), h0[1] - rng.uniform(3.5, 5.0)
        elif kind == "strike":
            x, z = side * rng.uniform(3.4, 4.0), h0[1] + rng.uniform(-1.0, 1.5)
        elif kind == "flee":
            x, z = side * rng.uniform(3.0, 3.6), h0[1] + rng.uniform(-1.0, 2.0)
        else:
            x, z = side * rng.uniform(3.0, 4.8), h0[1] + rng.uniform(-2.5, 3.0)
        for _ in range(30):  # spawn clear of the creatures already placed
            z = float(np.clip(z, *ZONE_Z))
            x = float(np.clip(abs(x), xmin, ZONE_X[1] + 0.2)) * side
            if all(hypot(x - o.data[0][0], z - o.data[0][1]) > self.rad + o.rad + 0.4 for o in others):
                break
            z += rng.uniform(-2.5, 2.5)
            x = side * (abs(x) + rng.uniform(-0.8, 0.8))
        h = atan2(h0[0] - x, h0[1] - z) if kind in ("look", "strike", "chase", "approach") else rng.uniform(-pi, pi)
        if kind in ("idle", "wander", "flee"):
            h = rng.uniform(-pi, pi)
        speed = 0.0
        phase = rng.random()
        out = []
        hop_clock = rng.random()
        wander_dir = rng.uniform(-pi, pi)
        react = 0.25 + rng.random() * 0.2
        hopper = spec["plan"] in ("hopper", "blob")
        for i in range(n):
            t = i * self.DT
            hx, hz = hero_pos(min(t, dur))
            want_v, want_h = 0.0, h
            att = 0.0
            if kind == "idle":
                pass
            elif kind == "look":
                if t > react:
                    want_h = atan2(hx - x, hz - z)
            elif kind == "wander":
                want_v = vw_ * 0.9
                want_h = wander_dir + 0.5 * sin(0.9 * t + side)
            elif kind == "approach":
                tx, tz = side * (xmin + 0.2), hz + 0.4
                d = hypot(tx - x, tz - z)
                want_h = atan2(tx - x, tz - z) if d > 0.4 else atan2(hx - x, hz - z)
                want_v = vw_ if d > 0.4 else 0.0
            elif kind == "flee":
                if t > react:
                    ax, az = x - hx, z - hz
                    d = max(hypot(ax, az), 0.01)
                    ax, az = ax / d, az / d
                    # steer along the flat meadow, never into the hero's lane
                    ax += 0.9 * side * (1 if abs(x) < ZONE_X[1] - 0.6 else -1.2)
                    if z > ZONE_Z[1] - 1.0:
                        az = -abs(az) - 0.4
                    if z < ZONE_Z[0] + 1.0:
                        az = abs(az) + 0.4
                    want_h = atan2(ax, az)
                    want_v = vr_
            elif kind in ("chase", "strike"):
                tx, tz = side * (xmin + 0.1), hz - (0.0 if kind == "strike" else 1.4)
                d = hypot(tx - x, tz - z)
                if d > 0.5:
                    want_h = atan2(tx - x, tz - z)
                    want_v = min(vr_, max(vw_, d * 2.2 + 0.8))
                else:
                    want_h = atan2(hx - x, hz - z)
                    want_v = 0.0
                    att = 1.0
            if kind != "wander":
                # keep inside the flat zone
                pass
            for o in others:  # steer around creatures placed before this one
                ox, oz = o.data[min(i, len(o.data) - 1)][:2]
                d = hypot(x - ox, z - oz)
                if d < self.rad + o.rad + 0.6:
                    want_h = atan2(x - ox, z - oz)
                    want_v = max(want_v, vw_ * 0.8)
            dh = (want_h - h + pi) % (2 * pi) - pi
            w = 4.2 if want_v > vw_ else 2.6
            h += float(np.clip(dh, -w * self.DT, w * self.DT))
            if abs(dh) > 1.0:
                want_v *= 0.2  # turn before walking
            acc = 6.0 * self.DT
            speed += float(np.clip(want_v - speed, -acc * 1.5, acc))
            hop = 0.0
            if hopper:
                # advance only while airborne so landed feet stay put
                hop_clock += self.DT * (1.7 + speed * 0.5) if speed > 0.1 else 0.0
                f = hop_clock % 1.0
                air = 0.6
                if speed > 0.1 and f < air:
                    hop = 0.05 + 0.26 * max(spec["plan"] == "hopper", 0.6) * sin(pi * f / air)
                    ds = speed * self.DT / air
                else:
                    ds = 0.0
                if spec["plan"] == "blob":
                    hop = 0.0 if (speed <= 0.1 or f >= air) else 0.28 * sin(pi * f / air)
            else:
                ds = speed * self.DT
            xp, zp = x, z
            x += ds * sin(h)
            z += ds * cos(h)
            x = float(np.clip(abs(x), xmin, ZONE_X[1] + 0.3)) * side
            z = float(np.clip(z, ZONE_Z[0] - 1.0, ZONE_Z[1] + 1.0))
            for o in others:  # hard separation along z once x is fixed (last resort after steering)
                ox, oz = o.data[min(i, len(o.data) - 1)][:2]
                dx, dz = x - ox, z - oz
                R = self.rad + o.rad + 0.02
                if hypot(dx, dz) < R:
                    z = oz + (1 if dz >= 0 else -1) * sqrt(max(R * R - dx * dx, 0.0))
            if not hopper:  # legs follow the ground actually covered (clamps and separation included)
                A_, duty_ = gait(spec)
                phase += hypot(x - xp, z - zp) * duty_ / (2 * A_)
            look = 0.0
            graze = 0.0
            if kind in ("idle", "wander") and speed < 0.2:
                look = 0.7 * sin(t * 1.7 + side * 2)
                graze = max(0.0, sin(t * 1.3 + side)) if not spec["hostile"] else 0.0
            out.append((x, z, h, phase, speed, look, graze, att, hop))
        self.data = np.array(out)

    def at(self, t):
        f = t / self.DT
        i = int(min(max(f, 0), len(self.data) - 2))
        a = f - i
        return self.data[i] * (1 - a) + self.data[i + 1] * a if a > 0 else self.data[i]


def climate_of(i):
    return climates[i]


def choose(world_index, ctx, seed):
    """Pick (species name, behaviour kind, side) triples for a shot from world and action context."""
    rng = random.Random(world_index * 7919 + seed * 31 + 5)
    clim = climates[world_index]
    pool = [n for n in animals if clim in SPECIES[n]["hab"]]
    wild = rng.sample(pool, k=min(len(pool), 2 + (ctx in ("explore", "talk"))))
    plan = []
    sides = [-1, 1]
    for j, n in enumerate(wild):
        if ctx == "combat" or ctx == "travel":
            kind = "flee"
        elif ctx == "explore":
            kind = ["wander", "look", "idle"][j % 3]
        else:
            kind = ["idle", "approach", "look"][j % 3]
        plan.append((n, kind, sides[j % 2] if j < 2 else -sides[(j) % 2]))
    foes = [n for n in creatures if clim in SPECIES[n]["hab"] or not rng.randrange(4)]
    if ctx == "combat" or (ctx == "travel" and rng.random() < 0.6):
        n = rng.choice(foes)
        side = rng.choice(sides)
        plan.append((n, "strike" if ctx == "combat" else "chase", side))
    if ctx == "explore" and rng.random() < 0.34:
        plan.append((rng.choice(foes), "idle", rng.choice(sides)))
    return plan


def count_species():
    return len(animals), len(creatures)
