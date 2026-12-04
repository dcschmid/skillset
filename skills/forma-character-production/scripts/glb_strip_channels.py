#!/usr/bin/env python3
# Strip animation channels that target gameplay-owned nodes (vehicle root, wheel spin) from a GLB and compact the buffer.
# usage: python3 glb_strip_channels.py IN.glb OUT.glb node,node,...   (plain Python, also runs under Blender's Python)
# The game drives these nodes itself; a baked clip on them would fight the gameplay code. Origin: Mika Blaze pilot.
import json, struct, sys
if len(sys.argv) != 4 or sys.argv[1] in ("-h", "--help"):
    print("usage: python3 glb_strip_channels.py IN.glb OUT.glb node,node,..."); sys.exit(0 if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help") else 2)
src, dst = sys.argv[1], sys.argv[2]; DROP = set(sys.argv[3].split(","))
raw = open(src, "rb").read(); L = struct.unpack("<I", raw[12:16])[0]; g = json.loads(raw[20:20+L])
o = 20 + L; BL = struct.unpack("<I", raw[o:o+4])[0]; BIN = raw[o+8:o+8+BL]
names = [n.get("name", "") for n in g["nodes"]]; removed = 0
for a in g.get("animations", []):
    keep = [c for c in a["channels"] if names[c["target"]["node"]] not in DROP]; removed += len(a["channels"]) - len(keep)
    used = sorted({c["sampler"] for c in keep}); remap = {o: i for i, o in enumerate(used)}
    a["samplers"] = [a["samplers"][o] for o in used]
    for c in keep: c["sampler"] = remap[c["sampler"]]
    a["channels"] = keep
# ---- accessor references
refs = []                                   # (container, key) pairs holding an accessor index
for m in g.get("meshes", []):
    for p in m["primitives"]:
        for k in p["attributes"]: refs.append((p["attributes"], k))
        if "indices" in p: refs.append((p, "indices"))
        for t in p.get("targets", []):
            for k in t: refs.append((t, k))
for s in g.get("skins", []):
    if "inverseBindMatrices" in s: refs.append((s, "inverseBindMatrices"))
for a in g.get("animations", []):
    for smp in a["samplers"]: refs.append((smp, "input")); refs.append((smp, "output"))
used_acc = sorted({c[k] for c, k in refs}); amap = {old: i for i, old in enumerate(used_acc)}
for c, k in refs: c[k] = amap[c[k]]
g["accessors"] = [g["accessors"][i] for i in used_acc]
# ---- bufferViews referenced by accessors and images
bv_refs = [(acc, "bufferView") for acc in g["accessors"] if "bufferView" in acc] + [(im, "bufferView") for im in g.get("images", []) if "bufferView" in im]
used_bv = sorted({c[k] for c, k in bv_refs}); bmap = {old: i for i, old in enumerate(used_bv)}
newbin = bytearray(); newbvs = []
for old in used_bv:
    bv = dict(g["bufferViews"][old]); start = bv.get("byteOffset", 0); data = BIN[start:start + bv["byteLength"]]
    while len(newbin) % 4: newbin += b"\0"
    bv["byteOffset"] = len(newbin); newbin += data; newbvs.append(bv)
while len(newbin) % 4: newbin += b"\0"
for c, k in bv_refs: c[k] = bmap[c[k]]
g["bufferViews"] = newbvs; g["buffers"][0]["byteLength"] = len(newbin)
js = json.dumps(g, separators=(",", ":")).encode(); js += b" " * ((4 - len(js) % 4) % 4)
out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(newbin)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(newbin), 0x004E4942) + bytes(newbin)
open(dst, "wb").write(out); print("removed channels", removed, "accessors", len(used_acc), "bin bytes", BL, "->", len(newbin))
