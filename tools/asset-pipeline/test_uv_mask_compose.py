import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPT = Path(__file__).with_name("uv_mask_compose.py")
spec = importlib.util.spec_from_file_location("uv_mask_compose", SCRIPT)
composer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(composer)


def make_mask(path: Path, values: list[int]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("L", (4, 4))
    image.putdata(values)
    image.save(path, format="PNG")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def package(root: Path) -> None:
    face = make_mask(root / "masks/face.png", [0, 128] + [0] * 14)
    body = make_mask(root / "masks/body.png", [255] + [0] * 15)
    manifest = {
        "schemaVersion": "1.0.0",
        "maskSetId": "compose-test",
        "bodyProfileId": "body-v1",
        "bodyProfileVersion": "1.0.0",
        "uvProfileId": "uv-v1",
        "uvProfileVersion": "1.0.0",
        "resolution": [4, 4],
        "channel": "8-bit-grayscale",
        "maskValueSemantics": "0=outside,255=full-influence,intermediate=partial-influence",
        "overlapPolicy": "ALLOW",
        "requiredRegions": ["face", "torso"],
        "regions": [
            {"regionId": "face", "file": "masks/face.png", "sha256": face},
            {"regionId": "torso", "file": "masks/body.png", "sha256": body},
        ],
        "provenance": {
            "sourceDescription": "Synthetic test data",
            "licenseId": "CC0-1.0",
            "modificationAllowed": True,
            "redistributionAllowed": True,
        },
        "reviewStatus": "NOT_REVIEWED",
    }
    (root / "uv-regions.json").write_text(json.dumps(manifest), encoding="utf-8")


class UVMaskComposerTests(unittest.TestCase):
    def test_selected_regions_are_max_composited_and_tracked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "package"
            root.mkdir()
            package(root)
            output = Path(tmp) / "composite.png"
            result = composer.compose_masks(root, output, ["face", "torso"])
            with Image.open(output) as image:
                self.assertEqual(list(image.tobytes()[:2]), [255, 128])
            self.assertEqual(result["reviewStatus"], "GENERATED_REQUIRES_REVIEW")
            self.assertFalse(result["semanticReviewGranted"])
            self.assertEqual(len(result["selectedRegions"]), 2)
            self.assertTrue(output.with_suffix(".png.uv-mask.json").is_file())

    def test_missing_selected_region_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "package"
            root.mkdir()
            package(root)
            with self.assertRaises(composer.ComposeError):
                composer.compose_masks(root, Path(tmp) / "out.png", ["feet"])

    def test_existing_output_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "package"
            root.mkdir()
            package(root)
            output = Path(tmp) / "out.png"
            output.write_bytes(b"keep")
            with self.assertRaises(composer.ComposeError):
                composer.compose_masks(root, output, ["face"])

    def test_invalid_source_package_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "package"
            root.mkdir()
            (root / "uv-regions.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(composer.ComposeError):
                composer.compose_masks(root, Path(tmp) / "out.png", ["face"])


if __name__ == "__main__":
    unittest.main()
