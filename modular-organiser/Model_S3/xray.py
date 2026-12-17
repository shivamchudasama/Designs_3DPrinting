# /// script
# dependencies = ["numpy"]
# ///
"""An x-ray copy of s3_tower_with_roof.glb: bodies see-through with drawn edges, the mechanism in solid colours.

Shapes, names and positions are untouched; only the materials change and edge lines are added.   Run:  cad run xray.py
"""
import json
import struct
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
SRC, DST = HERE / "s3_tower_with_roof.glb", HERE / "s3_tower_xray.glb"

# part name: look.  look: colour, opacity, draw edges
LOOKS = {
    "shell": ("#8fb4cc", .08, True), "roof": ("#8fb4cc", .14, True), "handle": ("#8fb4cc", .16, True),
    "front_plate": ("#8fb4cc", .12, True), "label": ("#8fb4cc", .12, True), "grip_cap": ("#8fb4cc", .22, True),
    "drawer": ("#6a7fa8", .10, True),
    "runner": ("#2f7fd6", .45, True), "bar": ("#19c2c2", 1, False),
    "knob": ("#d8342c", 1, False), "rack": ("#ee7a22", 1, False), "spring": ("#f2c230", 1, False),
    "key": ("#8e44c9", 1, False), "clip": ("#22a565", 1, False), "roof_clip": ("#22a565", 1, False),
}
EDGE = "#44687f"
CREASE = 25                                           # degrees between two faces that count as an edge
SMALL = 5.0                                           # edge loops smaller than this (mm) are not drawn: the drawer's floor holes


def look_of(path):
    name = path.split("/")[-1]
    hits = [k for k in LOOKS if name == k or name.startswith(k + "_")]
    return max(hits, key=len)


def linear(hexcol):
    c = [int(hexcol[i:i+2], 16)/255 for i in (1, 3, 5)]
    return [round(v/12.92 if v <= .04045 else ((v + .055)/1.055)**2.4, 6) for v in c]


def main():
    raw = SRC.read_bytes()
    n = struct.unpack("<I", raw[12:16])[0]
    g, buf = json.loads(raw[20:20+n]), bytearray(raw[28+n:])
    buf = buf[:g["buffers"][0]["byteLength"]]

    def read(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        t, c = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]], {"SCALAR": 1, "VEC3": 3}[a["type"]]
        size = np.dtype(t).itemsize*c
        assert v.get("byteStride", size) == size and "sparse" not in a
        return np.frombuffer(buf, t, a["count"]*c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c).copy()

    def add(arr, kind, comp, target, **extra):
        buf.extend(b"\0"*(-len(buf) % 4))
        g["bufferViews"].append({"buffer": 0, "byteOffset": len(buf), "byteLength": arr.nbytes, "target": target})
        buf.extend(arr.tobytes())
        g["accessors"].append({"bufferView": len(g["bufferViews"]) - 1, "componentType": comp, "count": len(arr), "type": kind, **extra})
        return len(g["accessors"]) - 1

    def edges(prims):
        tri = np.vstack([read(p["attributes"]["POSITION"])[read(p["indices"]).ravel().astype(int)] for p in prims]).astype("f8")
        pts, idx = np.unique(tri.round(3), axis=0, return_inverse=True)
        f = idx.reshape(-1, 3)
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
        nrm = np.cross(pts[f[:, 1]] - pts[f[:, 0]], pts[f[:, 2]] - pts[f[:, 0]])
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
        order = np.lexsort((e[:, 1], e[:, 0]))
        e, face = e[order], np.tile(np.arange(len(f)), 3)[order]
        same = np.flatnonzero((e[1:] == e[:-1]).all(1))
        sharp = same[(nrm[face[same]]*nrm[face[same+1]]).sum(1) < np.cos(np.radians(CREASE))]
        used, seg = np.unique(e[sharp], return_inverse=True)
        seg = seg.reshape(-1, 2)
        group = np.arange(len(used))                  # join touching edges into loops
        while True:
            low = np.minimum(group[seg[:, 0]], group[seg[:, 1]])
            new = group.copy()
            np.minimum.at(new, seg[:, 0], low)
            np.minimum.at(new, seg[:, 1], low)
            if (new == group).all():
                break
            group = new
        lo, hi = np.full((len(used), 3), np.inf), np.full((len(used), 3), -np.inf)
        np.minimum.at(lo, group, pts[used])
        np.maximum.at(hi, group, pts[used])
        seg = seg[(hi - lo).max(1)[group[seg[:, 0]]] >= SMALL]
        used, seg = used[np.unique(seg)], np.unique(seg, return_inverse=True)[1]
        return pts[used].astype("<f4"), seg.reshape(-1).astype("<u4")

    users = {}
    for node in g["nodes"]:
        if "mesh" in node:
            users.setdefault(node["mesh"], set()).add(look_of(node["name"]))
    names = list(LOOKS)
    g["materials"] = []
    for k in names:
        col, op, _ = LOOKS[k]
        m = {"name": f"xray_{k}", "pbrMetallicRoughness": {"baseColorFactor": linear(col) + [op], "metallicFactor": 0, "roughnessFactor": .5}}
        if op < 1:
            m |= {"alphaMode": "BLEND", "doubleSided": True}
        g["materials"].append(m)
    g["materials"].append({"name": "xray_edges", "pbrMetallicRoughness": {"baseColorFactor": linear(EDGE) + [1], "metallicFactor": 0, "roughnessFactor": 1},
                           "extensions": {"KHR_materials_unlit": {}}})
    g["extensionsUsed"] = sorted(set(g.get("extensionsUsed", [])) | {"KHR_materials_unlit"})
    total = 0
    for i, mesh in enumerate(g["meshes"]):
        kinds = {("clip" if k == "roof_clip" else k) for k in users[i]}
        assert len(kinds) == 1, (i, kinds)
        k = kinds.pop()
        for p in mesh["primitives"]:
            p["material"] = names.index(k)
        if LOOKS[k][2]:
            pts, seg = edges(mesh["primitives"])
            pos = add(pts, "VEC3", 5126, 34962, min=pts.min(0).tolist(), max=pts.max(0).tolist())
            mesh["primitives"].append({"attributes": {"POSITION": pos}, "indices": add(seg, "SCALAR", 5125, 34963), "mode": 1, "material": len(names)})
            total += len(seg)//2
    buf.extend(b"\0"*(-len(buf) % 4))
    g["buffers"][0]["byteLength"] = len(buf)
    js = json.dumps(g, separators=(",", ":")).encode()
    js += b" "*(-len(js) % 4)
    DST.write_bytes(b"glTF" + struct.pack("<II", 2, 28 + len(js) + len(buf)) + struct.pack("<I", len(js)) + b"JSON" + js
                    + struct.pack("<I", len(buf)) + b"BIN\0" + buf)
    print(f"wrote {DST.name}: {DST.stat().st_size/1e6:.1f} MB, {len(users)} meshes, {total} edge lines")


if __name__ == "__main__":
    main()
