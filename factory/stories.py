"""Ten long example stories (>= 20 s each: ten cuts of 2.0-2.5 s).

Maintainer file used by catalog.py to write examples/long-NN.json. Every line is
1-6 words (D10). Camera "Auto" lets the engine pick far / medium / close from
the action context and never repeats a shot size twice in a row (S16).
"""

A = "Auto"
# (character index, world, action, camera, line)
RAW = [
    ("The Ember Gate", [(41, "am_fenrir"), (1337, "af_nova")], [
        (0, "Ember Rift", "Scout", A, "The gate glows. Stay close."),
        (1, "Ember Rift", "Sneak", A, "I hear something breathing below."),
        (0, "Basalt Gorge", "Signal", A, "Torches out. We cross now."),
        (1, "Basalt Gorge", "Dash", A, "Run! The ground is cracking!"),
        (0, "Basalt Gorge", "Power leap", A, "Jump! I will catch you!"),
        (1, "Ash Plains", "Sprint", A, "[cough] Smoke everywhere. Keep moving!"),
        (0, "Ash Plains", "Overhead chop", A, "Back, beast! This road's ours!"),
        (1, "Obsidian Spire", "Spear thrust", A, "Left flank open! Strike now!"),
        (0, "Obsidian Spire", "Victory pose", A, "It falls. The gate opens."),
        (1, "Sunspire", "Torch wave", A, "[laugh] Daylight. We made it!")]),
    ("Frostline Courier", [(777, "af_heart"), (4020, "am_echo")], [
        (0, "Frost Peak", "March", A, "Forty miles to the pass."),
        (1, "Frost Peak", "Look around", A, "Wolves behind us. Four, maybe five."),
        (0, "Glacier Run", "Retreat", A, "Slow steps. Do not provoke them."),
        (1, "Glacier Run", "Stumble recover", A, "Ice! Grab my hand!"),
        (0, "Glacier Run", "Long jump", A, "Leap the crack. Now, now!"),
        (1, "Pine Ridge", "Whirl dash", A, "[chuckle] They are faster than rumors."),
        (0, "Pine Ridge", "Shield bash", A, "Hold the line, courier!"),
        (1, "Pine Ridge", "Low sweep", A, "Down! I'll clear their legs."),
        (0, "Frost Peak", "Point ahead", A, "There. The beacon tower."),
        (1, "Frost Peak", "Banner wave", A, "Letters delivered. Winter can wait.")]),
    ("Tide of Lanterns", [(262, "af_bella"), (9001, "am_liam")], [
        (0, "Moon Harbor", "Slow walk", A, "The harbor lanterns are gone."),
        (1, "Moon Harbor", "Point ahead", A, "Someone sailed off with them."),
        (0, "Pearl Bay", "Scout", A, "Fresh footprints. Heading to the pier."),
        (1, "Pearl Bay", "Duck and weave", A, "Crossbow bolts! Take cover!"),
        (0, "Coral Shallows", "Hop skip", A, "Stones are slippery. Stay light."),
        (1, "Coral Shallows", "Sidestep slash", A, "[laugh] Missed me, pirate!"),
        (0, "Rust Harbor", "Charge", A, "Their ship is right there!"),
        (1, "Rust Harbor", "Kick", A, "Door's jammed. Let me help."),
        (0, "Rust Harbor", "Hammer smash", A, "Chain broken. Lanterns are free!"),
        (1, "Moon Harbor", "Triumphant leap", A, "The whole bay is shining again.")]),
    ("Desert Cartographer", [(5150, "am_michael"), (303, "af_sarah")], [
        (0, "Dune Ruins", "Look around", A, "My map says the spire's here."),
        (1, "Dune Ruins", "Scout", A, "Maps lie. Sand moves daily."),
        (0, "Ivory Dunes", "Warm up", A, "[chuckle] Then I'll draw a new one."),
        (1, "Ivory Dunes", "Sneak", A, "Quiet. Something moves under us."),
        (0, "Salt Flats", "Sprint", A, "Scorpion! Biggest I ever saw!"),
        (1, "Salt Flats", "Crouch strike", A, "Got its tail. Keep running!"),
        (0, "Copper Canyon", "Vault", A, "Over the rocks, then left."),
        (1, "Copper Canyon", "Spin strike", A, "No more chasing us today."),
        (0, "Dune Ruins", "Beckon", A, "Look. The spire, finally!"),
        (1, "Dune Ruins", "Victory pose", A, "Now put it on the map.")]),
    ("Cherry Heights Race", [(88, "af_kore"), (2468, "am_puck")], [
        (0, "Cherry Heights", "Warm up", A, "Three laps. Loser buys dinner."),
        (1, "Cherry Heights", "Point ahead", A, "Bold. You can't even vault."),
        (0, "Jade Terraces", "Sprint", A, "Watch me fly past you!"),
        (1, "Jade Terraces", "Double hop", A, "[laugh] Steps are my specialty!"),
        (0, "Maple Hollow", "Dash", A, "Shortcut through the orchard!"),
        (1, "Maple Hollow", "Duck and weave", A, "Branches! Where did those come from?"),
        (0, "Starfall Meadow", "Long jump", A, "Gap ahead. Jump or lose!"),
        (1, "Starfall Meadow", "Power leap", A, "Jumping higher. Beat that!"),
        (0, "Cherry Heights", "Stumble recover", A, "Whoa! Almost lost it."),
        (1, "Cherry Heights", "Triumphant leap", A, "Dinner is on you!")]),
    ("The Crystal Lock", [(1999, "af_jessica"), (610, "am_onyx")], [
        (0, "Crystal Isles", "Scout", A, "The lock is made of crystal."),
        (1, "Crystal Isles", "Signal", A, "Three tones open it. Listen."),
        (0, "Violet Marsh", "Slow walk", A, "Marsh lights lead the way."),
        (1, "Violet Marsh", "Look around", A, "Careful. That is no lantern."),
        (0, "Mushroom Dell", "Parry stance", A, "Bog creature! Guard your left!"),
        (1, "Mushroom Dell", "Leap slash", A, "[cough] Spores! Cut and move!"),
        (0, "Crystal Isles", "Thunder slam", A, "Break the shell. Now!"),
        (1, "Crystal Isles", "Cross guard", A, "Holding. Play the tones!"),
        (0, "Crystal Isles", "Torch wave", A, "One, two, three. Open!"),
        (1, "Aurora Fields", "Victory pose", A, "Behind the lock, endless light.")]),
    ("Storm Keep Siege", [(7070, "am_adam"), (123, "af_alloy")], [
        (0, "Storm Keep", "Guard walk", A, "Clouds are gathering. Manned walls!"),
        (1, "Storm Keep", "Banner wave", A, "Raise the banner. They'll see."),
        (0, "Thunder Mesa", "March", A, "Archers ready on my mark."),
        (1, "Thunder Mesa", "Charge", A, "Fire! Then forward!"),
        (0, "Thunder Mesa", "Shield bash", A, "Hold the bridge!"),
        (1, "Storm Keep", "Whirl dash", A, "Lightning struck their ram!"),
        (0, "Storm Keep", "Sword rush", A, "[laugh] The storm fights with us!"),
        (1, "Storm Keep", "Hammer smash", A, "Gate is safe. Press on."),
        (0, "Aurora Fields", "Retreat", A, "They're running. Let them go."),
        (1, "Storm Keep", "Victory pose", A, "Dawn comes. We still stand.")]),
    ("The Mushroom Market", [(3141, "af_sky"), (2718, "am_santa")], [
        (0, "Mushroom Dell", "Beckon", A, "Fresh spores! Best prices anywhere!"),
        (1, "Mushroom Dell", "Look around", A, "Cheap? Smells like a trick."),
        (0, "Mushroom Dell", "Warm up", A, "[chuckle] Taste one. Trust me."),
        (1, "Lantern Fen", "Duck and weave", A, "Thief! He took my satchel!"),
        (0, "Lantern Fen", "Hop skip", A, "Stop him! Over the stalls!"),
        (1, "Lantern Fen", "Sprint", A, "Faster! He's turning left!"),
        (0, "Maple Hollow", "Kick", A, "Cart down! Ha, nowhere to run."),
        (1, "Maple Hollow", "Low sweep", A, "Got the satchel. Bring him."),
        (0, "Mushroom Dell", "Point ahead", A, "[laugh] Free spores for everyone!"),
        (1, "Mushroom Dell", "Victory pose", A, "Never again. I mean it.")]),
    ("Sunrise Relay", [(444, "af_nicole"), (8888, "am_eric")], [
        (0, "Sunspire", "Torch wave", A, "Light the first beacon, Mara."),
        (1, "Sunspire", "Sprint", A, "Running east. Light the next."),
        (0, "Amber Wood", "Dash", A, "Through the forest. Stay low."),
        (1, "Amber Wood", "Sneak", A, "Bandits camp near the road."),
        (0, "Amber Wood", "Crouch strike", A, "Quiet now. Take them down."),
        (1, "Crimson Grove", "Long jump", A, "Gap ahead! Jump with me!"),
        (0, "Crimson Grove", "Stumble recover", A, "[cough] Almost fell. Keep going!"),
        (1, "Emerald Vale", "March", A, "Last hill. I see the tower."),
        (0, "Emerald Vale", "Torch wave", A, "Final beacon lit. Look!"),
        (1, "Sunspire", "Triumphant leap", A, "Every tower answers. The relay holds.")]),
    ("Moonlit Duel", [(5, "am_santa"), (9876, "af_aoede")], [
        (0, "Moon Harbor", "Parry stance", A, "You came alone. Brave."),
        (1, "Moon Harbor", "Cross guard", A, "Only fools bring crowds."),
        (0, "Moon Harbor", "Sword rush", A, "Then let the tide decide."),
        (1, "Obsidian Spire", "Sidestep slash", A, "Too slow, old friend."),
        (0, "Obsidian Spire", "Spin strike", A, "[chuckle] Is that your best?"),
        (1, "Obsidian Spire", "Overhead chop", A, "No. This is."),
        (0, "Starfall Meadow", "Duck and weave", A, "Close one. You've improved."),
        (1, "Starfall Meadow", "Whirl dash", A, "Practice. Every night, alone."),
        (0, "Starfall Meadow", "Beckon", A, "Enough. Walk with me."),
        (1, "Moon Harbor", "Victory pose", A, "Together we sail at dawn.")]),
]

STORIES = []
for title, chars, shots in RAW:
    STORIES.append(
        dict(
            title=title,
            scenes=[
                dict(world=w, action=a, camera=c, voice=chars[who][1], hero=chars[who][0], line=l)
                for who, w, a, c, l in shots
            ],
        )
    )
