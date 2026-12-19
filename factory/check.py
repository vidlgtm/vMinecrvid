"""Maintainer-only, offline checks. No model or GPU required."""

from pathlib import Path
import json, soundfile as sf, numpy as np
from render import validate
from scene import Stage
from catalog import voices, actions, cameras

cfg = json.load(open("settings.json"))
for file in [Path("story.json"), *Path("examples").glob("*.json")]:
    validate(json.load(open(file)), cfg)
for v in voices:
    audio = sf.info(f"public/voices/{v}.wav")
    assert audio.duration > 5 and audio.channels == 1
for i, s in enumerate(json.load(open("public/catalog.json"))["shots"]):
    st = Stage(s)
    for a in range(len(actions)):
        st.a = a
        st.s["hero"] = (i * 1097 + a) % 10000
        for n in range(40):
            st.cam = n % len(cameras)
            cam, boxes = st.frame(n / 12, 3.4, n % 2, bool(n % 2))
            assert (
                np.isfinite(cam).all()
                and np.isfinite(boxes).all()
                and len(boxes) < 100000
            )
for file in ["Render.ipynb", "Render.ipynb.json"]:
    for cell in json.load(open(file))["cells"][1:]:
        compile("".join(cell["source"]), file, "exec")
assert Path("Render.ipynb").read_bytes() == Path("Render.ipynb.json").read_bytes()
print("OK: 4000 geometry samples, 20 voice references, templates and Colab syntax")
