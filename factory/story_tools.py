"""Maintainer tool: python factory/story_tools.py split story.json
Splits any line above 6 words into several cuts, keeping world/action/voice/hero
and switching the camera to Auto so every cut gets a different shot size."""

import json, sys
from contract import words, split_line
from catalog import MAX_WORDS

if len(sys.argv) == 3 and sys.argv[1] == "split":
    story = json.load(open(sys.argv[2]))
    scenes = []
    for s in story["scenes"]:
        if words(s["line"]) <= MAX_WORDS:
            scenes.append(s)
            continue
        for part in split_line(s["line"]):
            scenes.append(dict(s, camera="Auto", line=part))
    story["scenes"] = scenes
    json.dump(story, open(sys.argv[2], "w"), indent=2, ensure_ascii=False)
    print("cuts:", len(scenes))
else:
    print(__doc__)
