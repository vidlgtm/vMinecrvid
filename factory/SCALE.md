# SCALE — real-world proportions used by the engine (SPEC S7)

The world uses 1 unit = 1 metre. Sources are common ergonomic and architectural references (adult height 1.7-1.9 m, door 2.0-2.1 m, stair riser 0.18 m, eye height about 1.6 m, ceilings 2.4-2.7 m).

| Thing | Real range | In engine | Enforced by |
|---|---|---|---|
| Adult hero (with hair, blocky style) | 1.7-1.9 m body | 2.2 m nominal (`scene.HERO_H`, stylised blocky head) | `check.py` framing test uses it |
| Hero leg length (hip to sole) | 0.8-0.95 m | 0.74-0.92 m | ground contact assert in `Stage.frame` |
| Door and gate | 2.0-2.1 m | huts 1.3-1.8 m wall + roof (props.py), arches 2.6 m | props census |
| Fence/banner pole | 2.5-3.5 m | 3.0 m | props.py |
| Deer shoulder | 0.9-1.1 m | 0.85 + 0.46 body | creatures.SPECIES |
| Fox / cat / rabbit | 0.25-0.4 m | 0.3-0.5 m | creatures.SPECIES |
| Large hostile creatures | fantasy | 1.9-2.6 m | creatures.SPECIES |

Honest limits: the hero is stylised (large head, 2.2 m) to read at distance; creature sizes are approximate and are not scientifically measured per species.
