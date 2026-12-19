"""Rebuild original synthetic voice references and example dialogue."""

import re, soundfile as sf, sys, pathlib
from kokoro_onnx import Kokoro
from catalog import voices, lines

base = pathlib.Path(sys.argv[1])
model = Kokoro(str(base / "kokoro-v1.0.int8.onnx"), str(base / "voices-v1.0.bin"))
for i, v in enumerate(voices):
    for text, dest in [
        (
            "Beyond the valley, a silver river winds through the forest. Take the eastern trail at sunrise, and follow the sound of water until you see the old stone tower.",
            f"public/voices/{v}.wav",
        )
    ] + (
        [(re.sub(r"\[.*?\]", "", lines[i]), f"{base}/line{i}.wav")]
        if i < len(lines)
        else []
    ):
        a, r = model.create(text, voice=v, speed=1.06, lang="en-us")
        print(dest, len(a) / r, flush=True)
        if "voices/" in dest:
            assert len(a) > r * 5
        sf.write(dest, a, r)
