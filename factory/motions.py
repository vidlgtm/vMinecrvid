"""Parametric hero motions for the actions added after the first ten (SPEC S8: 40).

Every motion is a row of numbers consumed by Stage.frame(); no keyframes and no
assets. Ground contact is guaranteed by scene.py's per-frame penetration test.
"""

D = dict(v=0.0, stride=1.0, cad=1.0, jh=0.0, jf=1.0, ta=0.0, tf=3.0, spin=0.0,
         lift0=0.65, la=0.0, lf=5.0, ll=0.0, a0=0.0, aa=0.23, af=5.0, big=False)

_rows = {
    "Overhead chop": dict(v=.5, stride=.5, lift0=1.5, la=1.1, lf=6, aa=.3, af=6, big=True),
    "Low sweep": dict(v=.8, stride=1.3, lift0=.3, la=.15, lf=4, a0=.5, aa=.5, af=4, ta=.6, tf=4),
    "Shield bash": dict(v=1.6, lift0=1.0, la=.3, lf=8, a0=-.5, aa=.3, af=8, ta=.3, tf=8),
    "Spear thrust": dict(v=.4, stride=.6, lift0=1.1, la=.1, lf=3, a0=-.2, aa=.6, af=7, ta=.25, tf=7),
    "Parry stance": dict(lift0=1.2, la=.4, lf=9, a0=-.6, aa=.5, af=9, ta=.35, tf=5),
    "Whirl dash": dict(v=2.6, stride=1.2, lift0=1.3, ta=.5, tf=6, spin=2, aa=.6, af=9),
    "Hammer smash": dict(v=.3, lift0=1.2, la=1.4, lf=4, aa=.2, ta=.25, tf=4, big=True),
    "Leap slash": dict(v=1.8, jh=1.0, lift0=.9, ll=1.5, ta=.3, aa=.5, af=6),
    "Sidestep slash": dict(v=1.2, stride=.9, ta=.8, tf=5, lift0=.9, la=.3, lf=5, aa=.5, af=5, a0=.3),
    "Hop skip": dict(v=1.4, stride=1.1, jh=.5, jf=1.8, lift0=.8, la=.3, lf=8),
    "Double hop": dict(v=1.0, jh=.7, jf=2.2, lift0=1.0, ll=.8),
    "Charge": dict(v=3.0, stride=1.3, cad=1.35, lift0=1.2, a0=-.3, aa=.15, af=9, ta=.1, tf=9),
    "March": dict(v=1.5, cad=.9, lift0=.5, la=.1, lf=4, ta=.05, tf=2),
    "Sneak": dict(v=.9, stride=.55, cad=.8, lift0=.45, ta=.12, tf=2),
    "Look around": dict(lift0=.5, la=.1, lf=3, ta=.8, tf=2.2),
    "Retreat": dict(v=-1.6, stride=.9, lift0=.9, a0=-.3, aa=.2, af=6, ta=.2, tf=4),
    "Victory pose": dict(lift0=2.5, la=.15, lf=4, ta=.3, tf=2, aa=.1, af=3),
    "Torch wave": dict(v=.5, stride=.5, lift0=1.8, la=.5, lf=7),
    "Banner wave": dict(lift0=2.2, la=.35, lf=3.5, ta=.25, tf=1.8, big=True),
    "Stumble recover": dict(v=1.3, stride=1.6, cad=1.4, ta=.7, tf=9, lift0=1.0, la=.8, lf=9),
    "Duck and weave": dict(v=1.8, stride=1.4, ta=.9, tf=7, lift0=.5, la=.4, lf=7),
    "Guard walk": dict(v=1.0, stride=.8, lift0=1.0, la=.08, lf=4, a0=-.6, aa=.05),
    "Kick": dict(v=.2, stride=1.7, cad=1.5, ta=.4, tf=7, lift0=.8),
    "Long jump": dict(v=2.2, jh=1.5, jf=.6, lift0=1.0, ll=1.6, ta=.2),
    "Slow walk": dict(v=.8, stride=.8, cad=.7, lift0=.4),
    "Beckon": dict(lift0=1.7, la=.7, lf=6, ta=.4, tf=2),
    "Point ahead": dict(lift0=1.57, la=.05, lf=2, ta=.2, tf=1.5),
    "Warm up": dict(stride=0.0, lift0=1.4, la=1.0, lf=5, jh=.25, jf=2.4, ta=.4, tf=3),
    "Crouch strike": dict(v=1.0, stride=1.9, cad=.9, lift0=1.0, la=.8, lf=7, a0=.2, aa=.5, af=7),
    "Triumphant leap": dict(v=1.0, jh=1.4, jf=.75, lift0=2.0, ll=.7, ta=.5, tf=3, spin=1),
}
MOTIONS = {k: {**D, **v} for k, v in _rows.items()}
