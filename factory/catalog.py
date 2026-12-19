"""Single source of truth for the literal choices a story may use.

Counts (SPEC S8) are enforced by factory/census.py, which check.py runs.
Changing a list here means regenerating public/catalog.json and the examples
(python factory/catalog.py), updating AGENTS.md, and re-running factory/check.py.
"""

import json, pathlib

MAX_WORDS = 6  # D10: spoken words per cut
MAX_SHOT = 2.5  # D10: seconds per cut (hard cap)
MIN_SHOT = 2.0  # shortest cut, so fast but readable

worlds = [
    "Emerald Vale", "Frost Peak", "Ember Rift", "Dune Ruins", "Cherry Heights",
    "Moon Harbor", "Amber Wood", "Crystal Isles", "Storm Keep", "Sunspire",
    "Coral Shallows", "Basalt Gorge", "Lantern Fen", "Obsidian Spire", "Maple Hollow",
    "Salt Flats", "Glacier Run", "Mushroom Dell", "Copper Canyon", "Starfall Meadow",
    "Jade Terraces", "Ash Plains", "Violet Marsh", "Thunder Mesa", "Pearl Bay",
    "Ivory Dunes", "Pine Ridge", "Rust Harbor", "Aurora Fields", "Crimson Grove",
]
# climate decides which wild animals live there (see creatures.py)
climates = (
    "grass snow fire desert grass coast grass coast fire desert "
    "coast fire grass fire grass desert snow grass desert grass "
    "grass fire grass desert coast desert snow coast snow grass"
).split()

actions = [
    "Sword rush", "Vault", "Spin strike", "Power leap", "Scout", "Thunder slam",
    "Dash", "Cross guard", "Signal", "Sprint",
    "Overhead chop", "Low sweep", "Shield bash", "Spear thrust", "Parry stance",
    "Whirl dash", "Hammer smash", "Leap slash", "Sidestep slash", "Hop skip",
    "Double hop", "Charge", "March", "Sneak", "Look around", "Retreat",
    "Victory pose", "Torch wave", "Banner wave", "Stumble recover", "Duck and weave",
    "Guard walk", "Kick", "Long jump", "Slow walk", "Beckon", "Point ahead",
    "Warm up", "Crouch strike", "Triumphant leap",
]
# context of every action: drives Auto camera size and creature behaviour
ctx_of = dict(
    combat="Sword rush|Spin strike|Thunder slam|Cross guard|Overhead chop|Low sweep|"
    "Shield bash|Spear thrust|Parry stance|Whirl dash|Hammer smash|Leap slash|"
    "Sidestep slash|Kick|Crouch strike|Charge",
    travel="Vault|Power leap|Dash|Sprint|Hop skip|Double hop|March|Retreat|Long jump|"
    "Duck and weave|Stumble recover|Guard walk|Slow walk|Triumphant leap",
    explore="Scout|Sneak|Signal|Point ahead|Torch wave|Banner wave|Look around",
    talk="Victory pose|Beckon|Warm up",
)
ACTION_CTX = {a: k for k, v in ctx_of.items() for a in v.split("|")}

# name -> (shot size class, hero height as a share of the frame height)
CAMERAS = {
    "Tracking": ("medium", 0.54),
    "Orbit": ("medium", 0.50),
    "Low angle": ("medium", 0.60),
    "Close up": ("close", 1.3),
    "Wide": ("far", 0.24),
    "Vista": ("far", 0.17),
    "Drone": ("far", 0.21),
    "Chase": ("medium", 0.50),
    "Face close": ("close", 1.7),
    "Push in": ("medium", 0.52),
}
cameras = list(CAMERAS) + ["Auto"]
camera_size = {k: v[0] for k, v in CAMERAS.items()}

voices = "am_fenrir af_heart am_echo af_bella am_michael af_kore am_liam af_sarah am_puck af_nova am_eric af_jessica am_onyx af_sky am_adam af_alloy am_santa af_aoede af_nicole af_river".split()

animals = (
    "Fox|Rabbit|Deer|Wolf|Boar|Sheep|Goat|Cow|Pony|Cat|Dog|Snow Bear|Raccoon|Badger|"
    "Squirrel|Frog|Hen|Duck|Crane|Owl|Penguin|Turtle|Lizard|Llama|Mouse"
).split("|")
creatures = (
    "Moss Husk|Bone Stalker|Cinder Crawler|Gel Cube|Ice Brute|Dune Scorpion|Ember Hound|"
    "Thorn Beast|Crystal Golem|Shade Spider|Storm Raptor|Bog Lurker|Iron Sentinel|"
    "Fang Boar|Ash Hulk"
).split("|")

prop_kinds = (
    "Hut|Watchtower|Lighthouse|Windmill|Bridge|Fountain|Obelisk|Campfire|"
    "Market stall|Cart|Boat|Banner post|Ruin arch|Crystal cluster|Lantern post"
).split("|")
prop_variants = "Small|Tall|Wide|Broken|Grand|Mossy|Ornate|Twin|Slim|Old".split("|")
props = [f"{v} {k}" for k in prop_kinds for v in prop_variants]

APPEARANCES = 200  # hero id -> template hero % 200, palette hero // 200

titles = [
    "The Lost Citadel", "Whiteout", "Heart of Fire", "The Sand Key", "Petal Runner",
    "Midnight Signal", "The Last Hunt", "Shattered Skies", "Thunder Watch", "The Sun Gate",
]
lines = [
    "The lost citadel. We found it!",
    "Hold on! The ice is breaking!",
    "[chuckle] You call that a dragon?",
    "The key was buried here.",
    "Catch me before petals fall!",
    "Light the beacon! Fleet incoming!",
    "Stay quiet. Those tracks are fresh.",
    "One wrong step, we fall!",
    "Shields up! The storm arrives!",
    "[laugh] I beat the sun!",
]


def catalog_dict(shots):
    return dict(
        worlds=worlds, actions=actions, cameras=cameras, voices=voices, titles=titles,
        shots=shots, camera_sizes=camera_size, animals=animals, creatures=creatures,
        props=props,
        limits=dict(maxWords=MAX_WORDS, maxShotSeconds=MAX_SHOT, appearances=APPEARANCES),
    )


if __name__ == "__main__":
    from stories import STORIES

    def write(path, obj):
        p = pathlib.Path(path)
        p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")

    cams = ["Tracking", "Low angle", "Orbit", "Wide", "Close up",
            "Low angle", "Tracking", "Orbit", "Close up", "Wide"]
    first = [
        dict(world=worlds[i], action=actions[i], camera=cams[i], voice=voices[i],
             hero=[12, 8, 4, 17, 2, 19, 5, 23, 14, 7][i], line=lines[i])
        for i in range(10)
    ]
    write("public/catalog.json", catalog_dict(first))
    for i, s in enumerate(first):
        write(f"examples/{i+1:02}.json", dict(title=titles[i], scenes=[s]))
    for n, st in enumerate(STORIES, 1):
        write(f"examples/long-{n:02}.json", dict(title=st["title"], scenes=st["scenes"]))
    write("story.json", dict(title=STORIES[0]["title"], scenes=STORIES[0]["scenes"]))
