#!/usr/bin/env python3
"""Small engine-independent GLB reader and animation evaluator (numpy only). Library for validate_glb.py / compare_glb.py.

    from gltf_eval import GLB
    g = GLB("driver.glb"); world, weights = g.pose("drive_idle", 0.5)
    world(g.byname["head"])          # 4x4 world matrix of a node at t = 0.5 s (glTF space: Y-up, metres)

Handles byteStride and sparse accessors (Blender writes morph targets sparse). Samples LINEAR/STEP channels;
rotations are normalised-lerped between neighbouring keys, which is exact enough for baked per-frame clips.
Origin: the Mika Blaze pilot (gltf_eval.py / validate_exports.py), merged into one reader.
"""
import json
import struct

import numpy as np

CT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


class GLB:
    def __init__(self, path):
        raw = open(path, "rb").read()
        if raw[:4] != b"glTF":
            raise ValueError(f"{path}: not a binary glTF (GLB) file")
        n = struct.unpack("<I", raw[12:16])[0]
        self.g = json.loads(raw[20:20 + n])
        o = 20 + n
        self.bin = raw[o + 8:o + 8 + struct.unpack("<I", raw[o:o + 4])[0]] if len(raw) > o else b""
        self.size = len(raw)
        self.N = self.g.get("nodes", [])
        self.parent = {c: i for i, nd in enumerate(self.N) for c in nd.get("children", [])}
        self.byname = {nd.get("name"): i for i, nd in enumerate(self.N)}

    def acc(self, i):
        """Accessor i as a float64 array of shape (count, components) (SCALAR -> (count,))."""
        a = self.g["accessors"][i]
        k = NC[a["type"]]
        dt = CT[a["componentType"]]
        if "bufferView" in a:
            bv = self.g["bufferViews"][a["bufferView"]]
            off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
            size = np.dtype(dt).itemsize * k
            stride = bv.get("byteStride")
            if stride and stride != size:
                rows = [np.frombuffer(self.bin, dt, k, off + r * stride) for r in range(a["count"])]
                arr = np.stack(rows) if rows else np.zeros((0, k), dt)
            else:
                arr = np.frombuffer(self.bin, dt, a["count"] * k, off).reshape(a["count"], k)
        else:
            arr = np.zeros((a["count"], k), dt)
        arr = arr.astype(np.float64)
        sp = a.get("sparse")
        if sp:
            iv = self.g["bufferViews"][sp["indices"]["bufferView"]]
            vv = self.g["bufferViews"][sp["values"]["bufferView"]]
            idx = np.frombuffer(self.bin, CT[sp["indices"]["componentType"]], sp["count"],
                                iv.get("byteOffset", 0) + sp["indices"].get("byteOffset", 0))
            val = np.frombuffer(self.bin, dt, sp["count"] * k,
                                vv.get("byteOffset", 0) + sp["values"].get("byteOffset", 0)).reshape(-1, k)
            arr = arr.copy()
            arr[idx.astype(np.int64)] = val
        if a.get("normalized") and dt in (np.uint8, np.uint16):
            arr = arr / float(np.iinfo(dt).max)
        return arr if k > 1 else arr[:, 0]

    def animation(self, name):
        for a in self.g.get("animations", []):
            if a.get("name") == name:
                return a
        raise KeyError(name)

    def duration(self, name):
        a = self.animation(name)
        return max(float(self.g["accessors"][s["input"]]["max"][0]) for s in a["samplers"])

    def pose(self, anim=None, t=0.0):
        """Return (world(node_index) -> 4x4, morph weights {mesh node index: array}) for clip `anim` at time t (s)."""
        T = {i: np.array(nd.get("translation", [0, 0, 0]), float) for i, nd in enumerate(self.N)}
        R = {i: np.array(nd.get("rotation", [0, 0, 0, 1]), float) for i, nd in enumerate(self.N)}
        S = {i: np.array(nd.get("scale", [1, 1, 1]), float) for i, nd in enumerate(self.N)}
        W = {}
        if anim is not None:
            a = self.animation(anim)
            for c in a["channels"]:
                smp = a["samplers"][c["sampler"]]
                ti = self.acc(smp["input"])
                vo = self.acc(smp["output"])
                node, path = c["target"].get("node"), c["target"]["path"]
                if node is None:
                    continue
                if len(ti) == 1:
                    k, u = 0, 0.0
                else:
                    k = int(np.clip(np.searchsorted(ti, t) - 1, 0, len(ti) - 2))
                    u = float(np.clip((t - ti[k]) / (ti[k + 1] - ti[k]), 0, 1))
                if smp.get("interpolation") == "STEP":
                    u = 0.0
                if path == "weights":
                    nw = len(vo) // len(ti)
                    v0 = vo[k * nw:(k + 1) * nw]
                    v1 = vo[(k + 1) * nw:(k + 2) * nw] if len(ti) > 1 else v0
                    W[node] = v0 + (v1 - v0) * u
                    continue
                v0 = vo[k]
                v1 = vo[k + 1] if len(ti) > 1 else v0
                if path == "rotation":
                    if np.dot(v0, v1) < 0:
                        v1 = -v1
                    q = v0 * (1 - u) + v1 * u
                    R[node] = q / np.linalg.norm(q)
                else:
                    ({"translation": T, "scale": S}[path])[node] = v0 * (1 - u) + v1 * u

        def local(i):
            if "matrix" in self.N[i]:            # glTF forbids animating nodes that use a matrix
                return np.array(self.N[i]["matrix"], float).reshape(4, 4).T
            x, y, z, w = R[i]
            M = np.eye(4)
            M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) @ np.diag(S[i])
            M[:3, 3] = T[i]
            return M

        cache = {}

        def world(i):
            if i not in cache:
                p = self.parent.get(i)
                cache[i] = local(i) if p is None else world(p) @ local(i)
            return cache[i]

        return world, W

    def mesh_points(self, node_index, world=None):
        """All POSITION vertices of a mesh node. Skinned meshes are returned in bind space (as the skin expects)."""
        nd = self.N[node_index]
        pts = [self.acc(p["attributes"]["POSITION"]) for p in self.g["meshes"][nd["mesh"]]["primitives"]]
        P = np.vstack(pts)
        if "skin" in nd or world is None:
            return P
        return (np.c_[P, np.ones(len(P))] @ world(node_index).T)[:, :3]

    def mesh_center(self, world, name):
        P = self.mesh_points(self.byname[name], world)
        return (P.min(0) + P.max(0)) / 2
