import importlib.util
import json
import struct
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("vfskin_validate.py")
spec = importlib.util.spec_from_file_location("vfskin_validate", SCRIPT)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


def write_test_png(path: Path, width: int = 2, height: int = 2, color_type: int = 6) -> None:
    # Header-only fixture is intentional: validator v1 verifies signature + IHDR,
    # not full PNG decompression/CRC. Production image decoding belongs to import.
    channels = {0: 1, 2: 3, 4: 2, 6: 4}[color_type]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(validator.PNG_SIGNATURE + struct.pack(">I", 13) + b"IHDR" + ihdr + b"\x00\x00\x00\x00")


def base_manifest() -> dict:
    return {
        "schemaVersion": "1.0.0",
        "assetId": "test-skin",
        "displayName": "Test Skin",
        "style": "anime",
        "bodyProfileId": "vf-female-base",
        "bodyProfileVersion": "0.1.0",
        "uvProfileId": "vf-female-uv",
        "uvProfileVersion": "0.1.0",
        "coverage": ["face", "neck", "torso", "arms", "hands", "legs", "feet"],
        "materialWorkflow": "mtoon",
        "textures": [
            {"role": "face-basecolor", "file": "textures/face.png", "width": 2, "height": 2, "channels": "RGBA", "colorSpace": "sRGB"},
            {"role": "body-basecolor", "file": "textures/body.png", "width": 2, "height": 2, "channels": "RGBA", "colorSpace": "sRGB"}
        ],
        "provenance": [{
            "creator": "Test Artist",
            "sourceUrl": "https://example.org/source",
            "licenseId": "CC0-1.0",
            "licenseUrl": "https://creativecommons.org/publicdomain/zero/1.0/",
            "retrievedAt": "2026-12-11",
            "originalFilename": "skin.png",
            "sha256": "a" * 64,
            "modificationAllowed": True,
            "redistributionAllowed": True
        }],
        "curationStatus": "READY_FOR_TECHNICAL_REVIEW"
    }


class VFSkinValidatorTests(unittest.TestCase):
    def make_package(self, root: Path, manifest: dict) -> None:
        write_test_png(root / "textures/face.png")
        write_test_png(root / "textures/body.png")
        (root / "skin.json").write_text(json.dumps(manifest), encoding="utf-8")

    def test_valid_package_passes_but_is_not_auto_published(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_package(root, base_manifest())
            result = validator.validate_package(root)
            self.assertTrue(result["valid"])
            self.assertEqual(result["effectiveStatus"], "READY_FOR_TECHNICAL_REVIEW")

    def test_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest()
            manifest["textures"][0]["file"] = "../outside.png"
            self.make_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("unsafe texture path" in issue for issue in result["issues"]))

    def test_missing_texture_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest()
            self.make_package(root, manifest)
            (root / "textures/body.png").unlink()
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("does not exist" in issue for issue in result["issues"]))

    def test_declared_dimensions_must_match_png_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest()
            manifest["textures"][0]["width"] = 2048
            self.make_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("do not match PNG" in issue for issue in result["issues"]))

    def test_non_png_texture_is_not_silently_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest()
            manifest["textures"][0]["file"] = "textures/face.webp"
            self.make_package(root, manifest)
            (root / "textures/face.webp").write_bytes(b"not-webp")
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("only PNG" in issue for issue in result["issues"]))

    def test_no_derivatives_license_stays_on_hold(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest()
            manifest["provenance"][0].update({
                "licenseId": "CC-BY-NC-ND-4.0",
                "modificationAllowed": False
            })
            self.make_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertEqual(result["effectiveStatus"], "HOLD_FOR_LICENSE_REVIEW")

    def test_placeholder_example_is_not_publishable(self):
        example = Path(__file__).parents[2] / "examples/skins/vfskin-anime-female.example"
        if not example.exists():
            self.skipTest("example package not present in this checkout")
        result = validator.validate_package(example)
        self.assertEqual(result["effectiveStatus"], "HOLD_FOR_LICENSE_REVIEW")
        self.assertTrue(any("placeholder" in warning for warning in result["warnings"]))


    def test_required_material_workflow_is_enforced(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest()
            del manifest["materialWorkflow"]
            self.make_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("materialWorkflow" in issue for issue in result["issues"]))

    def test_invalid_provenance_hash_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest()
            manifest["provenance"][0]["sha256"] = "not-a-hash"
            self.make_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("sha256" in issue for issue in result["issues"]))

if __name__ == "__main__":
    unittest.main()
