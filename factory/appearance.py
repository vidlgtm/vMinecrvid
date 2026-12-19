"""200 hero appearance templates (SPEC S8). Hero id h -> template h % 200, colour set h // 200.

A template is a distinct geometry combination: 6 hairstyles x 5 headgear x 4 back
pieces x 4 chest pieces = 480 combinations, of which 200 are used (fixed shuffle).
census.py proves the 200 templates have 200 different geometry fingerprints.
"""

import random
from catalog import APPEARANCES

_order = random.Random(2026).sample(range(6 * 5 * 4 * 4), APPEARANCES)


def template(hero):
    k = _order[hero % APPEARANCES]
    return dict(hair=k % 6, hat=k // 6 % 5, back=k // 30 % 4, chest=k // 120 % 4)


def decorate(tp, part, head, cloth, trim, steel, hair, scarf, sway):
    """Add the template geometry. part() is body space, head() is head space."""
    from numpy import array
    h = tp["hair"]
    if h == 1:  # mohawk
        for j in range(7):
            head(0, 0.38 + 0.04 * (j % 2), 0.28 - j * 0.09, 0.09, 0.18 + 0.05 * (j % 3), 0.085, hair)
    elif h == 2:  # long hair
        head(0, -0.28, -0.3, 0.7, 0.9, 0.1, hair)
        head(0, -0.55, -0.31, 0.6, 0.3, 0.09, hair * 0.9)
    elif h == 3:  # ponytail
        head(0, 0.05, -0.38, 0.14, 0.14, 0.14, hair)
        head(0, -0.12, -0.5, 0.12, 0.4, 0.12, hair * 0.9)
    elif h == 4:  # bun
        head(0, 0.46, -0.12, 0.26, 0.24, 0.26, hair)
    elif h == 5:  # spikes
        for j in range(-2, 3):
            head(j * 0.14, 0.45, 0.02, 0.09, 0.2 + 0.05 * abs(j), 0.09, hair)
    g = tp["hat"]
    if g == 1:
        head(0, 0.176, 0, 0.726, 0.093, 0.736, trim)
    elif g == 2:
        head(0, 0.33, 0, 0.74, 0.166, 0.74, steel)
        head(0, 0.233, 0.36, 0.754, 0.072, 0.069, trim)
    elif g == 3:
        head(0, 0.02, -0.06, 0.78, 0.74, 0.7, cloth * 0.85)
        head(0, 0.0, 0.26, 0.5, 0.5, 0.2, cloth * 0.55)
    elif g == 4:
        for j in range(5):
            head(-0.28 + j * 0.14, 0.43 + 0.08 * (j % 2), 0, 0.09, 0.14 + 0.1 * (j % 2), 0.09, trim)
        head(0, 0.34, 0, 0.74, 0.07, 0.74, trim)
    b = tp["back"]
    if b == 1:  # cape
        part(0, 0.24, -0.3 - 0.04 * sway, 0.62, 0.7, 0.04, cloth * 0.7)
        part(0, 0.56, -0.2, 0.7, 0.1, 0.12, trim)
    elif b == 2:  # backpack
        part(0, 0.36, -0.33, 0.44, 0.52, 0.22, "6a4b32")
        part(0, 0.56, -0.33, 0.4, 0.16, 0.24, "8b6842")
    elif b == 3:  # quiver
        part(0.1, 0.45, -0.3, 0.14, 0.6, 0.14, "5a3d2a")
        for j in range(3):
            part(0.1 + 0.03 * (j - 1), 0.82, -0.3, 0.03, 0.2, 0.03, "e8e0c8")
    c = tp["chest"]
    if c == 1:  # plate
        part(0, 0.37, 0.19, 0.5, 0.5, 0.05, steel)
        part(0, 0.2, 0.19, 0.46, 0.08, 0.06, trim)
    elif c == 2:  # pauldrons
        for s in (-1, 1):
            part(s * 0.46, 0.64, 0, 0.3, 0.12, 0.34, steel)
            part(s * 0.46, 0.7, 0, 0.2, 0.06, 0.24, trim)
    elif c == 3:  # sash and pouches
        part(0.0, 0.38, 0.19, 0.1, 0.78, 0.03, "6b4026")
        for j in range(3):
            part(-0.2 + j * 0.2, 0.12, 0.22, 0.13, 0.13, 0.1, "7d5a38")
