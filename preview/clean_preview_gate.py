#!/usr/bin/env python3
"""Clean-preview gate: no waist triangle, squash, proportion shift.
Muse Fringe 2027-01-01. Pure maths, no external code execution.
Rules: base-skin hide-cull only (game masks), garments never culled;
girth neighbour ratio cap; garment girth floor = max covered regions;
length/height/head/hands/feet held; footwear = foot transform."""
MAX_RATIO = 1.12
CHAINS = (["hip","lowBelly","waist","chest","neck"],
          ["chest","shoulder","upperArm","forearm"],
          ["hip","thigh","calf"])
GARMENT_REGIONS = {"jacket":["chest","waist","shoulder","upperArm"],
  "top":["chest","waist"], "bottom":["hip","thigh"], "footwear":["calf"]}

def cap_gradient(world):
    w = dict(world)
    for chain in CHAINS:
        for _ in range(8):
            for a, b in zip(chain, chain[1:]):
                hi, lo = max(w[a], w[b]), min(w[a], w[b])
                if hi / lo > MAX_RATIO:
                    mid = (hi + lo) / 2
                    w[a] = min(max(w[a], mid/MAX_RATIO**0.5), mid*MAX_RATIO**0.5)
                    w[b] = min(max(w[b], mid/MAX_RATIO**0.5), mid*MAX_RATIO**0.5)
    return w

def garment_girth(world, kind):
    return max(world[r] for r in GARMENT_REGIONS[kind])

def cull_decision(piece_label, layer, masks):
    # Game rule: cull base skin under opaque garment; never cull garment.
    return piece_label == "base" and bool(masks)

def gate(height_before, height_after, skin_through_px, hole_px):
    assert abs(height_after-height_before) <= 0.01, "height/proportion shift"
    assert skin_through_px == 0, "waist triangle / skin poke"
    assert hole_px == 0, "waist hole"
    return True

if __name__ == "__main__":
    w = cap_gradient({"hip":1.3,"lowBelly":1.0,"waist":0.9,"chest":1.34,
      "neck":1.1,"shoulder":1.3,"upperArm":1.34,"forearm":1.2,"thigh":1.3,"calf":1.1})
    for chain in CHAINS:
        for a,b in zip(chain,chain[1:]):
            assert max(w[a],w[b])/min(w[a],w[b]) <= MAX_RATIO+1e-6,(a,b,w)
    assert garment_girth(w,"jacket") >= w["chest"]
    assert cull_decision("base","torso",["mask"]) and not cull_decision("jacket","torso",["mask"])
    assert gate(1.80,1.805,0,0)
    print("clean preview gate OK", {k:round(v,3) for k,v in w.items()})
