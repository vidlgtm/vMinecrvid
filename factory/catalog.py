import json, pathlib

worlds = [
    "Emerald Vale",
    "Frost Peak",
    "Ember Rift",
    "Dune Ruins",
    "Cherry Heights",
    "Moon Harbor",
    "Amber Wood",
    "Crystal Isles",
    "Storm Keep",
    "Sunspire",
]
actions = [
    "Sword rush",
    "Vault",
    "Spin strike",
    "Power leap",
    "Scout",
    "Thunder slam",
    "Dash",
    "Cross guard",
    "Signal",
    "Sprint",
]
cameras = ["Tracking", "Orbit", "Low angle", "Close up", "Wide"]
voices = "am_fenrir af_heart am_echo af_bella am_michael af_kore am_liam af_sarah am_puck af_nova am_eric af_jessica am_onyx af_sky am_adam af_alloy am_santa af_aoede af_nicole af_river".split()
titles = [
    "The Lost Citadel",
    "Whiteout",
    "Heart of Fire",
    "The Sand Key",
    "Petal Runner",
    "Midnight Signal",
    "The Last Hunt",
    "Shattered Skies",
    "Thunder Watch",
    "The Sun Gate",
]
lines = [
    "The lost citadel. We finally found it!",
    "Hold on! The ice is breaking beneath us!",
    "[chuckle] You call that a dragon?",
    "The key was buried here all along.",
    "Catch me before the last petal falls!",
    "Light the beacon! The fleet is coming!",
    "Stay quiet. Those tracks are fresh.",
    "One wrong step and we fall forever.",
    "Shields up! Here comes the storm!",
    "[laugh] I knew we could beat the sun!",
]
if __name__ == "__main__":

    def write(path, obj):
        pathlib.Path(path).write_text(json.dumps(obj, indent=2) + "\n")

    shots = [
        dict(
            world=w,
            action=actions[i],
            camera=cameras[[0, 2, 1, 4, 3, 2, 0, 1, 3, 4][i]],
            voice=voices[i],
            hero=[12, 8, 4, 17, 2, 19, 5, 23, 14, 7][i],
            line=lines[i],
        )
        for i, w in enumerate(worlds)
    ]
    write(
        "public/catalog.json",
        dict(
            worlds=worlds,
            actions=actions,
            cameras=cameras,
            voices=voices,
            titles=titles,
            shots=shots,
        ),
    )
    for i, s in enumerate(shots):
        write(f"examples/{i+1:02}.json", dict(title=titles[i], scenes=[s]))
    story = [shots[0]] + [
        dict(s, hero=12, voice=voices[0], line=l)
        for s, l in zip(
            shots[1:5],
            [
                "The northern path is sealed!",
                "Wait! That fire hides a passage.",
                "Jump before the bridge collapses!",
                "[chuckle] Welcome to the secret garden.",
            ],
        )
    ]
    write("story.json", dict(title=titles[0], scenes=story))
