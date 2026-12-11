import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("inspect_avatar_blender.py")
spec = importlib.util.spec_from_file_location("inspect_avatar_blender", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class BlenderEvidenceTests(unittest.TestCase):
    def test_topology_fingerprint_ignores_face_start_vertex_and_winding(self):
        a = module.topology_fingerprint(
            4, [(0, 1), (1, 2), (2, 3), (3, 0)], [(0, 1, 2, 3)]
        )
        b = module.topology_fingerprint(
            4, [(3, 0), (2, 3), (1, 2), (0, 1)], [(2, 1, 0, 3)]
        )
        self.assertEqual(a, b)

    def test_topology_fingerprint_changes_when_connectivity_changes(self):
        a = module.topology_fingerprint(
            4, [(0, 1), (1, 2), (2, 3), (3, 0)], [(0, 1, 2, 3)]
        )
        b = module.topology_fingerprint(
            4, [(0, 1), (1, 3), (3, 2), (2, 0)], [(0, 1, 3, 2)]
        )
        self.assertNotEqual(a, b)

    def test_empty_bounds(self):
        self.assertIsNone(module.finite_bounds([]))

    def test_file_sha256_matches_standard_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "source.bin"
            path.write_bytes(b"avatar-source")
            self.assertEqual(
                module.file_sha256(path),
                hashlib.sha256(b"avatar-source").hexdigest(),
            )


if __name__ == "__main__":
    unittest.main()
