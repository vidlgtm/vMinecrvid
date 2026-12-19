"""Camera framing and creature measurements used by check.py (SPEC S16, S17)."""

import numpy as np
from catalog import CAMERAS
import scene

BANDS = dict(far=(0.0, 0.30), medium=(0.36, 0.70), close=(1.0, 9.0))


def project(cam, pts, aspect):
    """pts (n,3) -> (x, y) in units of frame height, origin at frame centre (y up), and depth."""
    eye, right, up, look, zoom = cam[0:3], cam[3:6], cam[6:9], cam[9:12], float(cam[21])
    q = pts - eye
    zc = q @ look
    x = (q @ right) * zoom / zc
    y = (q @ up) * zoom / zc
    return x, y, zc


def corners(body):
    """All 8 corners of every oriented box of the hero (body rows: centre, 3 half-axes, colour...)."""
    c = body[:, :3]
    ax = body[:, 3:12].reshape(-1, 3, 3)
    pts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                pts.append(c + sx * ax[:, 0] + sy * ax[:, 1] + sz * ax[:, 2])
    return np.vstack(pts)


def framing(stage, cam, portrait):
    """Return dict(ratio, clipped, depth) for the current frame of a Stage."""
    last = stage.last
    aspect = 9 / 16 if portrait else 16 / 9
    root_z, jump = last["z"], last["jump"]
    foot = np.array([[0.0, jump, root_z]])
    head = np.array([[0.0, jump + scene.HERO_H, root_z]])
    _, yf, _ = project(cam, foot, aspect)
    _, yh, _ = project(cam, head, aspect)
    ratio = float(abs(yh[0] - yf[0]))
    x, y, zc = project(cam, corners(last["hero"]), aspect)
    # The body (head, feet, shoulders) must stay inside the frame; a weapon or arm tip may cross a side edge
    core = np.array([[sx * 0.5, jump + dy, root_z] for sx in (-1, 0, 1) for dy in (0.0, 1.1, scene.HERO_H)])
    cx, cy, _ = project(cam, core, aspect)
    clipped = bool((np.abs(y) > 0.5).any() or (np.abs(cx) > 0.5 * aspect).any() or (np.abs(cy) > 0.5).any() or (zc < 0.3).any())
    return dict(ratio=ratio, clipped=clipped, depth=float(zc.min()))
