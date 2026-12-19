"""Story contract shared by render.py, check.py and the tools (SPEC S1, S9, S16).

Rules for every cut (D10): 1-6 spoken English words, at most 2.5 s of video.
Shot sizes (far / medium / close) never repeat twice in a row (S16); the camera
"Auto" lets the engine choose the size from the action so a weak model cannot
get this wrong.
"""

import re
from catalog import (worlds, actions, cameras, voices, camera_size, CAMERAS,
                     ACTION_CTX, MAX_WORDS, MAX_SHOT)

TAGS = r"\[(laugh|chuckle|cough)\]"
SIZES = ("far", "medium", "close")
# preferred shot size for each action context (S16)
CTX_SIZE = dict(explore="far", combat="medium", travel="medium", talk="close")


def clean(line):
    return re.sub(TAGS, "", line)


def words(line):
    return len(clean(line).split())


def resolve_cameras(scenes):
    """Return copies of scenes with a concrete camera; Auto follows the context."""
    out, prev, used = [], None, {}
    for i, s in enumerate(scenes):
        s = dict(s)
        if s["camera"] == "Auto":
            ctx = ACTION_CTX[s["action"]]
            size = CTX_SIZE[ctx]
            if re.search(r"[?]|" + TAGS, s["line"]) and ctx != "combat":
                size = "close"  # emotion or a question is a reaction shot
            if size == prev:
                size = SIZES[(SIZES.index(size) + 1 + (i % 2)) % 3]
                if size == prev:
                    size = SIZES[(SIZES.index(size) + 1) % 3]
            names = [n for n, v in CAMERAS.items() if v[0] == size]
            k = used.get(size, 0)
            used[size] = k + 1
            s["camera"] = names[(k + i) % len(names)]
        prev = camera_size[s["camera"]]
        out.append(s)
    return out


def validate(story, cfg):
    def need(ok, msg):
        if not ok:
            raise ValueError(msg)

    need(cfg["orientation"] in ("landscape", "portrait"), "settings.json: orientation must be landscape or portrait")
    need(cfg["height"] in (360, 540, 720, 1080) and cfg["fps"] in (12, 24, 30), "settings.json: height 720/1080 and fps 24/30")
    need(isinstance(story.get("title"), str) and isinstance(story.get("scenes"), list) and story["scenes"],
         "story.json needs a string title and a non-empty scenes list")
    for i, s in enumerate(story["scenes"], 1):
        for k in ("world", "action", "camera", "voice", "hero", "line"):
            need(k in s, f"scene {i}: missing field '{k}'")
        for k, v in (("world", worlds), ("action", actions), ("camera", cameras), ("voice", voices)):
            need(s[k] in v, f"scene {i}: {k} '{s[k]}' is not in public/catalog.json")
        need(type(s["hero"]) == int and 0 <= s["hero"] < 10000, f"scene {i}: hero must be an integer 0..9999")
        line = s["line"]
        need(isinstance(line, str) and line.isascii() and len(line) <= 100, f"scene {i}: line must be ASCII, up to 100 chars")
        need(not re.search(r"[\[\]]", clean(line)), f"scene {i}: only [laugh] [chuckle] [cough] tags are allowed")
        need(re.search("[A-Za-z]", clean(line)) is not None, f"scene {i}: line needs English words")
        n = words(line)
        need(1 <= n <= MAX_WORDS,
             f"scene {i}: line has {n} words; the limit is {MAX_WORDS} per cut (~{MAX_SHOT}s). "
             "Split it into more cuts (see tools: python factory/story_tools.py split story.json)")
    sizes = [camera_size[s["camera"]] for s in resolve_cameras(story["scenes"])]
    for i in range(1, len(sizes)):
        need(sizes[i] != sizes[i - 1],
             f"scenes {i} and {i+1} use the same shot size ({sizes[i]}); alternate far/medium/close or use camera 'Auto'")


def split_line(line, limit=MAX_WORDS):
    """Split long dialogue on sentence ends, then by words, into cuts of <= limit words."""
    tag = re.match(TAGS + r"\s*", line)
    head = tag.group(0) if tag else ""
    parts = re.findall(r"[^.!?]+[.!?]*", clean(line))
    out = []
    for p in parts:
        w = p.split()
        for j in range(0, len(w), limit):
            out.append(" ".join(w[j : j + limit]))
    if out:
        out[0] = head + out[0]
    return out
