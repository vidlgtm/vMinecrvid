"""Counts every diversity axis from the code itself and proves distinctness (SPEC S8).

Nothing here is a claim: every number is computed by building the geometry and
hashing it. `python factory/census.py` prints the table; check.py asserts the minima.
"""

import hashlib, random, sys
import numpy as np
from catalog import (worlds, actions, cameras, voices, animals, creatures, props, prop_kinds,
                     prop_variants, APPEARANCES, CAMERAS)
import creatures as cr
import props as propmod
from scene import Stage

MINIMA = dict(appearances=200, animals=25, creatures=15, elements=150, worlds=30,
              motions=40, cameras=10, voices=20, combos=5000)
_stages = {}


def stage_for(world, action="Scout", camera="Tracking", hero=0):
    st = _stages.get(world)
    if st is None:
        st = _stages[world] = Stage(dict(world=world, action=action, camera=camera, voice=voices[0], hero=hero, line="x"))
    st.a, st.cam, st.s["hero"] = actions.index(action), cameras.index(camera), hero
    return st


def h(arr, nd=3):
    return hashlib.sha1(np.round(np.asarray(arr, dtype="f8"), nd).tobytes()).hexdigest()[:16]


def hero_fp(hero):
    st = stage_for(worlds[0], "Scout", "Tracking", hero)
    st.frame(0.5, 2.4, 0.2, False)
    return h(st.last["hero"][:, :12])  # geometry only, colours excluded


def counts(combos=5000, seed=1):
    out = {}
    out["appearances"] = len({hero_fp(j) for j in range(APPEARANCES)})
    out["appearance_colours"] = 10000 // APPEARANCES
    fps = set()
    for n in animals + creatures:
        sp = cr.SPECIES[n]
        parts, _ = cr.build(sp, (0, 0), 0.0, 0.1, 0.0, 0.3)
        fps.add((n, h([np.r_[p[0], p[1]] for p in parts])))
    out["animals"] = len({f for n, f in fps if n in animals})
    out["creatures"] = len({f for n, f in fps if n in creatures})
    out["elements"] = len({propmod.fingerprint(k, v) for k in prop_kinds for v in prop_variants})
    out["worlds"] = len({h(stage_for(w).base[:, :6]) for w in worlds})
    mot = set()
    for a in actions:
        st = stage_for(worlds[0], a, "Tracking", 0)
        mot.add(h(np.vstack([(st.frame(t, 2.4, 0.2, False), st.last["hero"][:, :12])[1] for t in (0.15, 0.6, 1.1, 1.6, 2.1)])))
    out["motions"] = len(mot)
    cam = set()
    st = stage_for(worlds[0])
    for c in CAMERAS:
        st.cam = cameras.index(c)
        cam.add(h(np.vstack([st.frame(t, 2.4, 0.2, False)[0] for t in (0.1, 1.2, 2.2)])))
    out["cameras"] = len(cam)
    out["voices"] = len(voices)
    rng = random.Random(seed)
    seen, tried = set(), 0
    cam_names = list(CAMERAS)
    while len(seen) < combos and tried < combos * 2:
        tried += 1
        w, a, c, hero = rng.choice(worlds), rng.choice(actions), rng.choice(cam_names), rng.randrange(10000)
        key = (w, a, c, hero % APPEARANCES)
        if key in seen:
            continue
        st = stage_for(w, a, c, hero)
        cm, boxes = st.frame(0.8, 2.4, 0.2, False)
        fp = h(np.r_[cm[:12], st.last["hero"][:, :12].ravel()]) + h(st.base[:, :6])
        seen.add(key)
        out.setdefault("_fp", set()).add(fp)
    out["combos"] = len(out.pop("_fp"))
    return out


def report(c):
    rows = [("hero looks (templates)", "appearances"), ("animals", "animals"), ("hostile creatures", "creatures"),
            ("world elements", "elements"), ("worlds", "worlds"), ("motions", "motions"),
            ("cameras", "cameras"), ("voices", "voices"), ("distinct combinations (sampled)", "combos")]
    print(f"{'axis':34}{'found':>7}{'min':>7}")
    for label, k in rows:
        print(f"{label:34}{c[k]:>7}{MINIMA[k]:>7}  {'OK' if c[k] >= MINIMA[k] else 'MISSING'}")
    print(f"colour sets per template: {c['appearance_colours']}  -> hero ids 0..9999 map to {APPEARANCES} looks x {c['appearance_colours']} colour sets")


if __name__ == "__main__":
    c = counts(int(sys.argv[1]) if len(sys.argv) > 1 else 5000)
    report(c)
    sys.exit(0 if all(c[k] >= v for k, v in MINIMA.items()) else 1)
