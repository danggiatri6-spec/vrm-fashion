import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("audit_avatar_package.py")
spec = importlib.util.spec_from_file_location("audit_avatar_package", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class AvatarPackageAuditTests(unittest.TestCase):
    def test_inventory_hashes_files_and_never_approves(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "makehuman-source"
            root.mkdir()
            (root / "body.obj").write_text("v 0 0 0\\n")
            (root / "skin.png").write_bytes(b"not-a-real-png")
            (root / "LICENSE.txt").write_text("CC0")
            report = module.inspect_package(root)
            self.assertEqual(report["fileCount"], 3)
            self.assertTrue(report["evidenceHints"]["geometryFilesPresent"])
            self.assertTrue(report["evidenceHints"]["textureFilesPresent"])
            self.assertEqual(report["validationStatus"], "INCOMPLETE_REQUIRES_MANUAL_REVIEW")
            self.assertEqual(len(report["files"][0]["sha256"]), 64)

    def test_rejects_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "package"
            root.mkdir()
            target = root / "real.txt"
            target.write_text("safe")
            link = root / "linked.txt"
            try:
                link.symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation unavailable")
            with self.assertRaises(ValueError):
                module.inspect_package(root)

    def test_empty_package_is_not_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = module.inspect_package(Path(tmp))
            self.assertEqual(report["fileCount"], 0)
            self.assertEqual(report["validationStatus"], "INCOMPLETE_REQUIRES_MANUAL_REVIEW")

if __name__ == "__main__":
    unittest.main()
