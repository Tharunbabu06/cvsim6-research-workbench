"""Static provenance/registration checks for display-only vessel join anchors."""
import os
import json
import math
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_glb(path):
    data = path.read_bytes()
    if data[:4] != b"glTF":
        raise ValueError("not a GLB")
    offset, document, binary = 12, None, None
    while offset < len(data):
        size, kind = struct.unpack_from("<I4s", data, offset)
        offset += 8
        chunk = data[offset:offset + size]
        offset += size
        if kind == b"JSON":
            document = json.loads(chunk.decode("utf-8").rstrip("\0 "))
        elif kind == b"BIN\0":
            binary = chunk
    return document, binary


def rotate_translate(point, quaternion, translation):
    x, y, z, w = quaternion
    vx, vy, vz = point
    uv = (y * vz - z * vy, z * vx - x * vz, x * vy - y * vx)
    uuv = (y * uv[2] - z * uv[1], z * uv[0] - x * uv[2], x * uv[1] - y * uv[0])
    return [point[k] + 2 * (w * uv[k] + uuv[k]) + translation[k] for k in range(3)]


@unittest.skipUnless((Path(os.environ.get('INVAERT_CLONE', ROOT)) / 'baseline_outputs/circulation3d_connections_20261203/normalized_mesh.json').is_file(), 'Requires external saved geometry inspection evidence')
class CirculationAnchorChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.anchor = json.loads((ROOT / "dashboard/static/circulation-anchors.json").read_text(encoding="utf-8"))
        cls.normalized = json.loads((Path(os.environ.get("INVAERT_CLONE", ROOT)) / "baseline_outputs/circulation3d_connections_20261203/normalized_mesh.json").read_text(encoding="utf-8"))
        cls.doc, cls.binary = read_glb(ROOT / "dashboard/static/anatomy/exterior.glb")

    def test_anchor_provenance_matches_unchanged_heart_asset(self):
        manifest = json.loads((ROOT / "dashboard/static/anatomy/manifest.json").read_text(encoding="utf-8"))
        exterior = next(v for v in manifest["assets"] if v["view"] == "exterior")
        self.assertEqual(self.anchor["source_glb_sha256"], exterior["sha256"])
        self.assertEqual(self.anchor["inspection_height"], 4.2)
        self.assertEqual(self.anchor["whole_view_hidden_meshes"], [
            "Aortic arch", "Bifurcation of pulmonary trunk", "Left pulmonary artery", "Right pulmonary artery"
        ])

    def test_saved_boundary_rings_register_on_the_named_source_meshes(self):
        center = self.normalized["centre"]
        scale = self.normalized["scale"]
        nodes = {node.get("name"): node for node in self.doc["nodes"] if "mesh" in node}
        expected = {
            "aorta": "Ascending aorta", "pulmonary": "Pulmonary trunk",
            "ivc": "Inferior vena cava (thoracic part)", "svc": "Superior vena cava",
            "pv_left": "Left superior pulmonary vein", "pv_right": "Right superior pulmonary vein",
        }
        self.assertEqual(set(expected), set(self.anchor["ports"]))
        for key, mesh_name in expected.items():
            with self.subTest(port=key):
                record = self.anchor["ports"][key]
                self.assertEqual(record["source_mesh"], mesh_name)
                node = nodes[mesh_name]
                primitive = self.doc["meshes"][node["mesh"]]["primitives"][0]
                accessor = self.doc["accessors"][primitive["attributes"]["POSITION"]]
                view = self.doc["bufferViews"][accessor["bufferView"]]
                start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
                stride = view.get("byteStride", 12)
                translation = node.get("translation", [0, 0, 0])
                quaternion = node.get("rotation", [0, 0, 0, 1])
                vertices = []
                for i in range(accessor["count"]):
                    local = struct.unpack_from("<3f", self.binary, start + i * stride)
                    world = rotate_translate(local, quaternion, translation)
                    vertices.append([(world[k] - center[k]) * scale for k in range(3)])
                for ring_point in record["ring"]:
                    nearest = min(math.dist(ring_point, vertex) for vertex in vertices)
                    self.assertLessEqual(nearest, 1e-5)

    def test_adapter_uses_scaled_measured_ports_and_preserves_caveat(self):
        geometry = (ROOT / "dashboard/static/circulation-geometry.js").read_text(encoding="utf-8")
        scene = (ROOT / "dashboard/static/circulation-scene.js").read_text(encoding="utf-8")
        self.assertIn("DISPLAY_HEIGHT/anchorDocument.inspection_height", scene)
        self.assertIn("portFrom(record,PORT_SCALE)", scene)
        self.assertIn("cuffGeometry(p,radius)", scene)
        self.assertIn("source records do not establish open ostia", scene.lower())
        self.assertIn("replacedMeshes.has(o.userData.sourceName)", scene)
        self.assertIn("anchorDocument.whole_view_hidden_meshes", scene)
        self.assertIn("centre).multiplyScalar(-modelScale)", scene)
        self.assertIn("outward_normal", (ROOT / "dashboard/static/circulation-anchors.json").read_text(encoding="utf-8"))
        self.assertIn("port.length", geometry)


if __name__ == "__main__":
    unittest.main()
