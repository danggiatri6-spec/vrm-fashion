import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPT = Path(__file__).with_name("uv_region_mask_validate.py")
spec = importlib.util.spec_from_file_location("uv_region_mask_validate", SCRIPT)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


def make_mask(path: Path, pixels: list[int], size=(4, 4)) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("L", size)
    image.putdata(pixels)
    image.save(path, format="PNG")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def base_manifest(root: Path) -> dict:
    pixels_a = [255] + [0] * 15
    pixels_b = [0, 255] + [0] * 14
    face_hash = make_mask(root / "masks/face.png", pixels_a)
    body_hash = make_mask(root / "masks/body.png", pixels_b)
    return {
        "schemaVersion": "1.0.0",
        "maskSetId": "test-uv-regions",
        "bodyProfileId": "body-female-v1",
        "bodyProfileVersion": "1.0.0",
        "uvProfileId": "uv-female-v1",
        "uvProfileVersion": "1.0.0",
        "resolution": [4, 4],
        "channel": "8-bit-grayscale",
        "maskValueSemantics": "0=outside,255=full-influence,intermediate=partial-influence",
        "overlapPolicy": "DISALLOW",
        "requiredRegions": ["face", "torso"],
        "regions": [
            {"regionId": "face", "file": "masks/face.png", "sha256": face_hash},
            {"regionId": "torso", "file": "masks/body.png", "sha256": body_hash},
        ],
        "provenance": {
            "sourceDescription": "Synthetic unit-test masks",
            "licenseId": "CC0-1.0",
            "modificationAllowed": True,
            "redistributionAllowed": True,
        },
        "reviewStatus": "NOT_REVIEWED",
    }


class UVRegionMaskValidatorTests(unittest.TestCase):
    def write_package(self, root: Path, manifest: dict) -> None:
        (root / "uv-regions.json").write_text(json.dumps(manifest), encoding="utf-8")

    def test_valid_package_is_only_ready_for_human_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_package(root, base_manifest(root))
            result = validator.validate_package(root)
            self.assertTrue(result["valid"])
            self.assertEqual(result["effectiveStatus"], "READY_FOR_HUMAN_REVIEW")
            self.assertFalse(result["semanticReviewGranted"])

    def test_hash_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest(root)
            manifest["regions"][0]["sha256"] = "0" * 64
            self.write_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("SHA-256" in issue for issue in result["issues"]))

    def test_wrong_dimensions_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest(root)
            manifest["resolution"] = [8, 8]
            self.write_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("dimensions" in issue for issue in result["issues"]))

    def test_rgb_mask_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest(root)
            path = root / "masks/face.png"
            Image.new("RGB", (4, 4), (255, 255, 255)).save(path)
            manifest["regions"][0]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            self.write_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("8-bit grayscale" in issue for issue in result["issues"]))

    def test_overlapping_regions_are_rejected_when_disallowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest(root)
            path = root / "masks/body.png"
            make_mask(path, [255] + [0] * 15)
            manifest["regions"][1]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            self.write_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("overlap" in issue for issue in result["issues"]))

    def test_missing_required_region_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest(root)
            manifest["regions"] = manifest["regions"][:1]
            self.write_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("missing required" in issue for issue in result["issues"]))

    def test_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest(root)
            manifest["regions"][0]["file"] = "../outside.png"
            self.write_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("unsafe mask path" in issue for issue in result["issues"]))

    def test_empty_mask_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest(root)
            path = root / "masks/face.png"
            make_mask(path, [0] * 16)
            manifest["regions"][0]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            self.write_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(any("entirely zero" in issue for issue in result["issues"]))


    def test_unhashable_manifest_values_are_reported_not_crashed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = base_manifest(root)
            manifest["overlapPolicy"] = []
            manifest["regions"][0]["regionId"] = ["face"]
            manifest["regions"][0]["file"] = ["masks/face.png"]
            self.write_package(root, manifest)
            result = validator.validate_package(root)
            self.assertFalse(result["valid"])
            self.assertTrue(result["issues"])

if __name__ == "__main__":
    unittest.main()
