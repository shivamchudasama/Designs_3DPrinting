"""Build an animated GLB (assembly + motion) from an OpenSCAD design.

    python tools/scad_to_glb.py <design>/<design>.scad

Reads <design>.motion.json next to the .scad and writes <design>.glb.
All coordinates are the .scad's own: millimetres, Z up.

motion.json: {"name": clip name, "parts": [ ... ]}, each part having
  name, part   label, and the value of the .scad's `part` selector to export
  color        "#rrggbb"
  pivot        [x, y, z] point it turns and scales about   (default origin)
  axis         [x, y, z] turning axis, right-hand rule     (default X)
  move         [[t, x, y, z], ...] offset from the exported pose
  turn         [[t, degrees], ...]
  scale        [[t, sx, sy, sz], ...]
  bend         {"box": [[min], [max]], "center": x, "length": L, "vector": [x, y, z]}
               vertices in the box shift by vector * (1 + cos) / 2 along X: a springy bar
  flex         [[t, 0..1], ...] how far it is bent
t is in seconds; motion eases between keys.
"""
import json, os, struct, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
import trimesh

OPENSCAD = os.environ.get("OPENSCAD", "C:/Program Files/OpenSCAD (Nightly)/openscad.com")
CREASE = np.cos(np.radians(30))   # sharper edges stay sharp
STEPS = 12                        # samples per key interval


def export(scad, part, folder):
    out = Path(folder) / f"{part}.stl"
    r = subprocess.run([OPENSCAD, "--backend=Manifold", "--export-format", "binstl", "-D", f'part="{part}"',
                        "-o", str(out), str(scad)], capture_output=True, text=True)
    if r.returncode or not out.exists():
        sys.exit(f"OpenSCAD failed on part '{part}':\n{r.stderr}")
    mesh = trimesh.load(out)
    mesh.update_faces(mesh.nondegenerate_faces(height=1e-6))   # slivers have no usable normal
    mesh.remove_unreferenced_vertices()
    return mesh


def shaded(mesh):
    """One vertex per face corner, with normals averaged across soft edges only."""
    fn, area = mesh.face_normals, mesh.area_faces
    around = [[] for _ in mesh.vertices]
    for i, face in enumerate(mesh.faces):
        for v in face:
            around[v].append(i)
    around = [np.array(a) for a in around]
    normals = np.empty((len(mesh.faces), 3, 3))
    for i, face in enumerate(mesh.faces):
        for k, v in enumerate(face):
            near = around[v][fn[around[v]] @ fn[i] >= CREASE]
            n = (fn[near] * area[near, None]).sum(0) if len(near) else fn[i]
            normals[i, k] = n / np.linalg.norm(n)
    return mesh.triangles.reshape(-1, 3), normals.reshape(-1, 3)


def eased(keys):
    """Smoothstep between keys, sampled so any viewer can play it linearly."""
    k = np.array(keys, float)
    if (np.diff(k[:, 0]) <= 0).any():
        sys.exit(f"key times must increase: {keys}")
    t, v = [k[0, 0]], [k[0, 1:]]
    for a, b in zip(k, k[1:]):
        for s in np.linspace(0, 1, STEPS + 1)[1:] if (a[1:] != b[1:]).any() else [1.0]:
            t.append(a[0] + (b[0] - a[0]) * s)
            v.append(a[1:] + (b[1:] - a[1:]) * s * s * (3 - 2 * s))
    return np.array(t), np.array(v)


class Glb:
    def __init__(self):
        self.data, self.views, self.accessors = bytearray(), [], []

    def add(self, array, kind, target=None, bounds=False):
        a = np.asarray(array, "<f4")
        view = {"buffer": 0, "byteOffset": len(self.data), "byteLength": a.nbytes}
        if target:
            view["target"] = target
        self.data += a.tobytes()
        self.views.append(view)
        acc = {"bufferView": len(self.views) - 1, "componentType": 5126, "count": len(a), "type": kind}
        if bounds:
            a2 = a.reshape(len(a), -1)
            acc.update(min=a2.min(0).tolist(), max=a2.max(0).tolist())
        self.accessors.append(acc)
        return len(self.accessors) - 1


def linear(hex_color):
    c = np.array([int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).tolist() + [1.0]


def build(scad):
    spec = json.loads(scad.with_suffix(".motion.json").read_text(encoding="utf-8"))
    glb, meshes, materials, channels, samplers = Glb(), [], [], [], []
    # glTF is in metres with Y up
    nodes = [{"name": scad.stem, "rotation": [-0.5 ** 0.5, 0, 0, 0.5 ** 0.5], "scale": [0.001] * 3, "children": []}]
    end = max(k[0] for p in spec["parts"] for c in ("move", "turn", "scale", "flex") for k in p.get(c, [[0]]))
    with tempfile.TemporaryDirectory() as tmp:
        for p in spec["parts"]:
            points, normals = shaded(export(scad, p["part"], tmp))
            pivot = np.array(p.get("pivot", [0, 0, 0]), float)
            prim = {"attributes": {"POSITION": glb.add(points - pivot, "VEC3", 34962, True),
                                   "NORMAL": glb.add(normals, "VEC3", 34962)}, "material": len(materials)}
            mesh = {"name": p["name"], "primitives": [prim]}
            if "bend" in p:
                b = p["bend"]
                d = (points[:, 0] - b["center"]) / b["length"]
                inside = (points >= b["box"][0]).all(1) & (points <= b["box"][1]).all(1) & (abs(d) <= 0.5)
                if not inside.any():
                    sys.exit(f"{p['name']}: no vertices in the bend box")
                shift = np.where(inside, (1 + np.cos(2 * np.pi * d)) / 2, 0)[:, None] * np.array(b["vector"], float)
                prim["targets"] = [{"POSITION": glb.add(shift, "VEC3", 34962, True)}]
                mesh["weights"] = [0.0]
            materials.append({"name": p["name"], "pbrMetallicRoughness": {
                "baseColorFactor": linear(p["color"]), "metallicFactor": 0.0, "roughnessFactor": 0.65}})
            meshes.append(mesh)
            node = {"name": p["name"], "mesh": len(meshes) - 1, "translation": pivot.tolist()}
            nodes.append(node)
            nodes[0]["children"].append(len(nodes) - 1)

            def track(path, t, values, kind):
                samplers.append({"input": glb.add(t, "SCALAR", bounds=True), "output": glb.add(values, kind), "interpolation": "LINEAR"})
                channels.append({"sampler": len(samplers) - 1, "target": {"node": len(nodes) - 1, "path": path}})

            for name in ("move", "turn", "scale", "flex"):
                if name not in p:
                    continue
                keys = p[name] + ([[end] + p[name][-1][1:]] if p[name][-1][0] < end else [])
                t, v = eased(keys)
                if name == "move":
                    node["translation"] = (pivot + v[0]).tolist()
                    track("translation", t, v + pivot, "VEC3")
                elif name == "turn":
                    axis = np.array(p.get("axis", [1, 0, 0]), float)
                    half = np.radians(v) / 2
                    q = np.hstack([np.sin(half) * axis / np.linalg.norm(axis), np.cos(half)])
                    node["rotation"] = q[0].tolist()
                    track("rotation", t, q, "VEC4")
                elif name == "scale":
                    node["scale"] = v[0].tolist()
                    track("scale", t, v, "VEC3")
                else:
                    mesh["weights"] = v[0].tolist()
                    track("weights", t, v, "SCALAR")
    doc = {"asset": {"version": "2.0", "generator": "scad_to_glb.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
           "nodes": nodes, "meshes": meshes, "materials": materials,
           "animations": [{"name": spec["name"], "channels": channels, "samplers": samplers}],
           "buffers": [{"byteLength": len(glb.data)}], "bufferViews": glb.views, "accessors": glb.accessors}
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    body = struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(glb.data), 0x004E4942) + bytes(glb.data)
    out = scad.with_suffix(".glb")
    out.write_bytes(struct.pack("<III", 0x46546C67, 2, 12 + len(body)) + body)
    print(f"{out}: {len(spec['parts'])} parts, {end:g} s, {out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(Path(sys.argv[1]).resolve())
