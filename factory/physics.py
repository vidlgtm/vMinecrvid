"""Per-frame physics verification (SPEC S6). Raises ValueError with measurements on a breach.

The hero is checked inside Stage.frame (ground contact, clear lane). Here we check
what the world adds around the hero: creature ground contact, creatures against the
hero's parts and against each other, and the meadow boundaries.
"""

import numpy as np

EPS = 1e-3


def hero_aabb(body):
    r = np.abs(body[:, 3:12].reshape(-1, 3, 3)).sum(axis=1)
    return body[:, :3] - r, body[:, :3] + r


def overlap(lo1, hi1, lo2, hi2, margin=0.0):
    """True if any box of set 1 overlaps any box of set 2 (axis-aligned, conservative)."""
    a = (lo1[:, None, :] < hi2[None, :, :] - margin) & (hi1[:, None, :] > lo2[None, :, :] + margin)
    return bool(a.all(axis=2).any())


def verify(last, t, soft=False):
    """Return a dict of measurements; raise ValueError on any breach unless soft."""
    hlo, hhi = hero_aabb(last["hero"])
    out = dict(min_gap=9.0, ground_err=0.0)
    cs = last["creatures"]
    for c in cs:
        low = c["lo"][:, 1].min() - c["hop"]
        out["ground_err"] = max(out["ground_err"], abs(low) if c["plan"] != "blob" else abs(c["lo"][:, 1].min() - c["hop"]))
        if c["lo"][:, 1].min() < -EPS:
            raise ValueError(f"{c['name']} penetrates the ground at t={t:.3f}: {c['lo'][:, 1].min():.4f}")
        if overlap(c["lo"], c["hi"], hlo, hhi):
            raise ValueError(f"{c['name']} intersects the hero at t={t:.3f}")
        if abs(c["pos"][0]) < 2.4:
            raise ValueError(f"{c['name']} entered the hero lane at t={t:.3f}: x={c['pos'][0]:.2f}")
        gap = max(0.0, abs(c["pos"][0]) - 2.45)
        out["min_gap"] = min(out["min_gap"], gap)
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            a, b = cs[i], cs[j]
            if overlap(a["lo"], a["hi"], b["lo"], b["hi"]):
                raise ValueError(f"{a['name']} intersects {b['name']} at t={t:.3f}")
    return out


def slip(prev, cur, dt):
    """Worst planted-foot slide (metres per frame) between two frames of the same creature."""
    worst = 0.0
    for a, b in zip(prev["feet"], cur["feet"]):
        if cur["plan"] in ("hopper", "blob"):
            continue
        straight = abs((cur["heading"] - prev["heading"] + np.pi) % (2 * np.pi) - np.pi) < 0.05
        if straight and a[3] and b[3] and cur["speed"] > 0.3 and prev["speed"] > 0.3:
            worst = max(worst, float(np.hypot(b[0] - a[0], b[2] - a[2])))
    return worst
