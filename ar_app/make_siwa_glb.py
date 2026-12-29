"""Build the AR model for Lab 3 from the student's own Candi Siwa OBJ.

Input : ../mymodel (1).obj  (Candi Siwa / Prambanan low-poly blockout,
        409 vertices / 594 triangles, 1 unit = 30.92 m, height 1.52 units)
Output: assets/candi_siwa.glb  (flat-shaded, 4 stone/gold materials, scaled
        to a 0.50 m tabletop miniature: real height 47 m -> model 0.50 m)
        assets/hotspots.json (5 bilingual educational hotspots with real
        surface positions/normals, provenance and sources)

Run from ar_app/:  python make_siwa_glb.py
"""
from __future__ import annotations

import json
import os

import numpy as np
import pygltflib as gltf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OBJ_PATH = os.path.join(ROOT, "mymodel (1).obj")
OUT_DIR = os.path.join(HERE, "assets")

# Real Candi Siwa is ~47 m tall and ~34 m wide; we keep the OBJ's proportions
# and scale the 1.52-unit blockout to a 0.50 m tabletop miniature.
TARGET_HEIGHT_M = 0.50
SOURCE_HEIGHT_UNITS = 1.52
SCALE = TARGET_HEIGHT_M / SOURCE_HEIGHT_UNITS

# Material groups by triangle-centroid height (unscaled OBJ units):
#   base (kaki + stairs)   y < 0.230
#   body + balustrade      y < 0.647
#   tiered roof + stupas   y < 1.400
#   crown finial (ratna)   y >= 1.400
MATERIALS = [
    ("kaki_candi", (0.42, 0.39, 0.35, 1.0)),
    ("tubuh_candi", (0.56, 0.52, 0.46, 1.0)),
    ("atap_bertingkat", (0.66, 0.61, 0.54, 1.0)),
    ("ratna_puncak", (0.82, 0.68, 0.26, 1.0)),
]


def load_obj(path):
    vertices, faces = [], []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("v "):
                vertices.append([float(x) for x in line.split()[1:4]])
            elif line.startswith("f "):
                idx = [int(tok.split("/")[0]) - 1 for tok in line.split()[1:]]
                for i in range(1, len(idx) - 1):  # fan-triangulate any polygon
                    faces.append([idx[0], idx[i], idx[i + 1]])
    return np.array(vertices, dtype=float), np.array(faces, dtype=int)


def classify(centroid_y):
    if centroid_y < 0.230:
        return 0
    if centroid_y < 0.647:
        return 1
    if centroid_y < 1.400:
        return 2
    return 3


def build_glb(vertices, faces, out_path):
    groups = [[] for _ in MATERIALS]
    for f in faces:
        tri = vertices[f]
        cy = float(tri[:, 1].mean())
        groups[classify(cy)].append(tri)

    doc = gltf.GLTF2()
    doc.asset = gltf.Asset(
        generator="Module5 make_siwa_glb.py (from mymodel (1).obj, CC0 student asset)"
    )
    scene = gltf.Scene(nodes=[])
    doc.scenes = [scene]
    doc.scene = 0

    binary_blob = b""
    total_tris = 0
    for gi, (mat_name, rgba) in enumerate(MATERIALS):
        tris = np.array(groups[gi], dtype=float)  # (ntri, 3, 3)
        if len(tris) == 0:
            continue
        total_tris += len(tris)
        # Flat per-face normals from the outward-wound OBJ triangles.
        normals = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        normals = normals / np.clip(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12, None)

        pos = (tris * SCALE).reshape(-1, 3).astype("<f4")
        norm = np.repeat(normals[:, None, :], 3, axis=1).reshape(-1, 3).astype("<f4")
        idx = np.arange(len(pos), dtype="<u2")

        pos_bytes = pos.tobytes()
        norm_bytes = norm.tobytes()
        idx_raw = idx.tobytes()
        idx_bytes = idx_raw + (b"\x00" * ((4 - len(idx_raw) % 4) % 4))

        pos_offset = len(binary_blob)
        binary_blob += pos_bytes
        norm_offset = len(binary_blob)
        binary_blob += norm_bytes
        idx_offset = len(binary_blob)
        binary_blob += idx_bytes

        doc.bufferViews.append(gltf.BufferView(
            buffer=0, byteOffset=pos_offset, byteLength=len(pos_bytes), target=gltf.ARRAY_BUFFER))
        pos_bv = len(doc.bufferViews) - 1
        doc.bufferViews.append(gltf.BufferView(
            buffer=0, byteOffset=norm_offset, byteLength=len(norm_bytes), target=gltf.ARRAY_BUFFER))
        norm_bv = len(doc.bufferViews) - 1
        doc.bufferViews.append(gltf.BufferView(
            buffer=0, byteOffset=idx_offset, byteLength=len(idx_raw), target=gltf.ELEMENT_ARRAY_BUFFER))
        idx_bv = len(doc.bufferViews) - 1

        doc.accessors.append(gltf.Accessor(
            bufferView=pos_bv, componentType=gltf.FLOAT, count=len(pos), type=gltf.VEC3,
            min=pos.min(axis=0).tolist(), max=pos.max(axis=0).tolist()))
        pos_acc = len(doc.accessors) - 1
        doc.accessors.append(gltf.Accessor(
            bufferView=norm_bv, componentType=gltf.FLOAT, count=len(norm), type=gltf.VEC3))
        norm_acc = len(doc.accessors) - 1
        doc.accessors.append(gltf.Accessor(
            bufferView=idx_bv, componentType=gltf.UNSIGNED_SHORT, count=len(idx), type=gltf.SCALAR))
        idx_acc = len(doc.accessors) - 1

        doc.materials.append(gltf.Material(
            name=mat_name,
            doubleSided=True,
            pbrMetallicRoughness=gltf.PbrMetallicRoughness(
                baseColorFactor=list(rgba), metallicFactor=0.05, roughnessFactor=0.85),
        ))
        mat_idx = len(doc.materials) - 1

        doc.meshes.append(gltf.Mesh(name=mat_name, primitives=[gltf.Primitive(
            attributes=gltf.Attributes(POSITION=pos_acc, NORMAL=norm_acc),
            indices=idx_acc, material=mat_idx)]))
        mesh_idx = len(doc.meshes) - 1

        doc.nodes.append(gltf.Node(mesh=mesh_idx, name=mat_name))
        scene.nodes.append(len(doc.nodes) - 1)

    doc.buffers.append(gltf.Buffer(byteLength=len(binary_blob)))
    doc.set_binary_blob(binary_blob)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc.save_binary(out_path)
    return total_tris


def scaled_point(pos, normal, offset_m=0.0015):
    p = np.array(pos, dtype=float) * SCALE
    n = np.array(normal, dtype=float)
    p = p + n * offset_m
    return [round(float(x), 5) for x in p], [float(x) for x in n]


def build_hotspots():
    # Positions are chosen on exterior faces of the OBJ (unscaled coordinates),
    # with outward unit normals; helper scales them into the 0.50 m model.
    specs = [
        dict(
            id="base",
            pos=(0.22, 0.13, 0.50128), normal=(0.0, 0.0, 1.0),
            name_en="Base (kaki candi)", name_id="Kaki Candi",
            text_en="The broad, stepped foundation represents Bhurloka, the earthly realm. "
                    "In the real Candi Siwa at Prambanan this stone platform is about 34 m "
                    "wide and lifts the shrine above the courtyard.",
            text_id="Fondasi bertingkat yang lebar ini melambangkan Bhurloka, alam duniawi. "
                    "Pada Candi Siwa di Prambanan, platform batu ini selebar sekitar 34 m "
                    "dan mengangkat bangunan suci di atas halaman candi.",
        ),
        dict(
            id="penampil",
            pos=(0.0, 0.40, 0.44630), normal=(0.0, 0.0, 1.0),
            name_en="Stairs & projecting porch (penampil)", name_id="Tangga & Penampil",
            text_en="A projecting porch (penampil) and stairway lead up to the shrine on "
                    "each side. This low-poly blockout models all four projections "
                    "symmetrically, capturing the temple's compact, four-sided plan.",
            text_id="Penampil dan tangga menuju teras terdapat pada keempat sisi candi. "
                    "Blockout low-poly ini memodelkan keempat penampil secara simetris, "
                    "menggambarkan denah candi yang ringkas dan bersisi empat.",
        ),
        dict(
            id="body",
            pos=(0.29106, 0.42, 0.17), normal=(1.0, 0.0, 0.0),
            name_en="Main body (tubuh candi / garbhagriha)", name_id="Tubuh Candi (Garbhagriha)",
            text_en="The square body represents Bhuvarloka, the middle realm. Inside the "
                    "real Candi Siwa is the garbhagriha (inner chamber) that houses a "
                    "statue of Shiva, while the outer walls carry carved reliefs.",
            text_id="Tubuh candi yang berbentuk bujur sangkar melambangkan Bhuvarloka, alam "
                    "pertengahan. Di dalam Candi Siwa terdapat garbhagriha (bilik utama) "
                    "tempat arca Siwa, sedangkan dinding luarnya dihiasi relief pahatan.",
        ),
        dict(
            id="roof",
            pos=(0.14, 0.77, 0.27166), normal=(0.0, 0.0, 1.0),
            name_en="Tiered roof (atap bertingkat)", name_id="Atap Bertingkat",
            text_en="The receding tiered roof represents Svarloka, the realm of the gods. "
                    "Rows of small corner stupas (ratna) crown each level and guide the "
                    "eye upward toward the summit.",
            text_id="Atap bertingkat yang makin mengecil melambangkan Svarloka, alam para "
                    "dewa. Barisan stupa kecil (ratna) di setiap sudut tingkat menuntun "
                    "pandangan ke arah puncak bangunan.",
        ),
        dict(
            id="stupa",
            pos=(0.0, 1.52, 0.0), normal=(0.0, 1.0, 0.0),
            name_en="Crown finial (ratna)", name_id="Ratna Puncak",
            text_en="The tall finial crowns the temple's vertical axis. In the real Candi "
                    "Siwa at Prambanan, the whole structure rises about 47 m above the "
                    "ground -- the tallest of the Prambanan temple compounds.",
            text_id="Ratna puncak menuntaskan sumbu vertikal candi. Pada Candi Siwa di "
                    "Prambanan, keseluruhan bangunan menjulang sekitar 47 m di atas tanah "
                    "-- yang tertinggi di kompleks Candi Prambanan.",
        ),
    ]
    hotspots = []
    for s in specs:
        position, normal = scaled_point(s["pos"], s["normal"])
        hotspots.append({
            "id": s["id"],
            "position": position,
            "normal": normal,
            "name_en": s["name_en"],
            "name_id": s["name_id"],
            "text_en": s["text_en"],
            "text_id": s["text_id"],
        })
    return hotspots


def write_hotspots(path):
    payload = {
        "model": "candi_siwa.glb",
        "scale_m_per_unit": round(SCALE, 6),
        "model_height_m": TARGET_HEIGHT_M,
        "provenance": "Converted from mymodel (1).obj -- Candi Siwa (Prambanan) "
                      "low-poly blockout, authored by Afzal (Module 3/4 course work). "
                      "Procedurally converted and flat-shaded by make_siwa_glb.py; no "
                      "external/downloaded asset was used.",
        "sources": [
            "Model geometry/metadata: mymodel (1).obj header ('Candi Siwa (Prambanan) "
            "low-poly blockout - make_siwa.py'; 1 unit = 30.92 m; tinggi 47 m; lebar 34 m).",
            "Educational background: UNESCO World Heritage Centre -- Prambanan Temple "
            "Compounds (whc.unesco.org/en/list/642/), accessed for general temple facts.",
        ],
        "hotspots": build_hotspots(),
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def main():
    vertices, faces = load_obj(OBJ_PATH)
    glb_path = os.path.join(OUT_DIR, "candi_siwa.glb")
    hotspots_path = os.path.join(OUT_DIR, "hotspots.json")
    total_tris = build_glb(vertices, faces, glb_path)
    write_hotspots(hotspots_path)

    extent = vertices.max(axis=0) - vertices.min(axis=0)
    print(f"source: {OBJ_PATH} ({len(vertices)} vertices, {len(faces)} triangles)")
    print(f"scale: {SCALE:.6f} m/unit -> {TARGET_HEIGHT_M:.2f} m high, "
          f"{extent[0] * SCALE:.3f} m wide")
    print(f"wrote {glb_path} ({os.path.getsize(glb_path) / 1024.0:.1f} KB, {total_tris} triangles)")
    print(f"wrote {hotspots_path} ({len(build_hotspots())} hotspots)")


if __name__ == "__main__":
    main()
