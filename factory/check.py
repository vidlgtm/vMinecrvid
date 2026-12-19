"""Maintainer-only, offline checks (no model, no GPU). Run: python factory/check.py [--quick]

Covers S1 (contract + clear errors), S5 (pacing rules), S6 (physics), S7 (scale),
S8 (census), S9 (cut length), S16 (camera sizes), S17 (living creatures), S13 (notebook).
"""

from pathlib import Path
import json, sys, time
import soundfile as sf, numpy as np
from contract import validate, resolve_cameras, words, split_line
from catalog import (voices, actions, cameras, worlds, CAMERAS, camera_size, MAX_SHOT, MIN_SHOT,
                     MAX_WORDS, catalog_dict)
import census, measure, physics
import scene

quick = "--quick" in sys.argv
t0 = time.time()
cfg = json.load(open("settings.json"))

# ---- S1/S9: every story and example obeys the contract; bad stories are rejected clearly
for file in [Path("story.json"), *sorted(Path("examples").glob("*.json"))]:
    st = json.load(open(file))
    validate(st, cfg)
    validate(st, dict(cfg, orientation="portrait"))
    if file.name.startswith("long-"):
        assert len(st["scenes"]) * MIN_SHOT >= 20, f"{file} is shorter than 20 s"
        assert len({s["world"] for s in st["scenes"]}) >= 3, f"{file} needs variety"

good = json.load(open("examples/long-01.json"))


def rejects(mutate, needle):
    bad = json.loads(json.dumps(good))
    mutate(bad)
    try:
        validate(bad, cfg)
    except ValueError as e:
        assert needle in str(e), f"wrong message: {e}"
        return
    raise AssertionError("contract accepted: " + needle)


rejects(lambda s: s["scenes"][0].update(line="One two three four five six seven."), "limit is 6")
rejects(lambda s: s["scenes"][0].update(world="Nowhere"), "world 'Nowhere'")
rejects(lambda s: s["scenes"][1].update(camera="Wide") or s["scenes"][0].update(camera="Wide"), "same shot size")
rejects(lambda s: s["scenes"][0].update(hero=12000), "hero must be")
rejects(lambda s: s["scenes"][0].pop("voice"), "missing field 'voice'")
rejects(lambda s: s["scenes"][0].update(line="Hello [shout] there"), "tags")
assert [words(x) for x in split_line("[laugh] The northern path is sealed. We must turn back before the storm arrives!")] == [5, 6, 2]
print("contract ok: stories, 10 long examples >= 20 s, 6 rejection tests")

# ---- voices
for v in voices:
    audio = sf.info(f"public/voices/{v}.wav")
    assert audio.duration > 5 and audio.channels == 1
print("voices ok:", len(voices))

# ---- S16/S6/S17 sampled frame tests
rng = np.random.default_rng(7)
frames = 0
worst_slip, moved, kinds = 0.0, 0, set()
ratio_seen = {k: [1e9, 0] for k in ("far", "medium", "close")}
for ai, a in enumerate(actions):
    w = worlds[(ai * 7) % len(worlds)]
    for ci, c in enumerate(CAMERAS):
        portrait = (ai + ci) % 2 == 1
        st = census.stage_for(w, a, c, (ai * 377 + ci * 91) % 10000)
        for t in (0.15, 0.8, 1.45, 2.1, 2.45):
            cam, boxes = st.frame(t, 2.5, 0.3, portrait)
            assert np.isfinite(cam).all() and np.isfinite(boxes).all() and len(boxes) < 100000
            physics.verify(st.last, t)
            m = measure.framing(st, cam, portrait)
            size = camera_size[c]
            lo, hi = measure.BANDS[size]
            assert lo <= m["ratio"] <= hi, f"{c}/{a}: hero is {m['ratio']:.2f} of frame height, {size} needs {lo}-{hi}"
            assert m["depth"] > (0.4 if size == "close" else 1.5), f"{c}: camera sticks to the hero ({m['depth']:.2f} m)"
            if size != "close":
                assert not m["clipped"], f"{c}/{a} t={t}: hero cut by the frame in a {size} shot"
            ratio_seen[size][0] = min(ratio_seen[size][0], m["ratio"])
            ratio_seen[size][1] = max(ratio_seen[size][1], m["ratio"])
            frames += 1
print("camera sizes ok (hero height share of frame):", {k: tuple(round(x, 2) for x in v) for k, v in ratio_seen.items()}, "frames:", frames)

# creatures: they move, face where they go, planted feet do not slide, nothing intersects
dt = 1 / 30
for ai, a in enumerate(actions):
    w = worlds[(ai * 11 + 3) % len(worlds)]
    st = census.stage_for(w, a, "Wide", (ai * 131) % 10000)
    prev, start = None, None
    for n in range(int(2.4 / dt)):
        st.frame(n * dt, 2.4, 0.2, False)
        physics.verify(st.last, n * dt)
        cur = st.last["creatures"]
        if prev:
            for p, c in zip(prev, cur):
                worst_slip = max(worst_slip, physics.slip(p, c, dt))
        if start is None:
            start = [c["pos"] for c in cur]
        prev = cur
    for c, p0 in zip(cur, start):
        kinds.add(c["kind"])
        moved += np.hypot(c["pos"][0] - p0[0], c["pos"][1] - p0[1]) > 0.2
assert worst_slip < 0.15, f"planted foot slides {worst_slip:.3f} m per frame (straight motion)"
assert moved >= 40 and {"flee", "chase", "strike", "wander", "look", "idle", "approach"} <= kinds, (moved, kinds)
print(f"creatures ok: behaviours {sorted(kinds)}, moving creatures {moved}, worst planted-foot slide on straight motion {worst_slip*1000:.0f} mm/frame at 30 fps")

# ---- S8: census
c = census.counts(1500 if quick else 5000)
census.report(c)
if quick:
    print("(--quick samples 1500 combinations; the full run proves 5000)")
assert all(c[k] >= v for k, v in census.MINIMA.items() if not (quick and k == "combos")), "census below the minima in SPEC S8"

# ---- catalog.json in sync with catalog.py
cat = json.load(open("public/catalog.json"))
want = catalog_dict(cat["shots"])
assert cat == json.loads(json.dumps(want)), "public/catalog.json is out of date: run python factory/catalog.py"

# ---- S13: both notebook copies compile and are identical
for file in ["Render.ipynb", "Render.ipynb.json"]:
    for cell in json.load(open(file))["cells"][1:]:
        compile("".join(cell["source"]), file, "exec")
assert Path("Render.ipynb").read_bytes() == Path("Render.ipynb.json").read_bytes()
print(f"OK in {time.time()-t0:.0f}s: contract, voices, camera sizes, physics, creatures, census, notebook")
