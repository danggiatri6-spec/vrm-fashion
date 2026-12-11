import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("asset_pipeline.py")
spec = importlib.util.spec_from_file_location("asset_pipeline", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class AssetPipelineTests(unittest.TestCase):
    def test_safe_zip_extract(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "ok.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("models/body.obj", "o body")
            target = root / "out"
            module.safe_extract(archive, target)
            self.assertEqual((target / "models/body.obj").read_text(), "o body")

    def test_reject_zip_path_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "bad.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("../escape.txt", "bad")
            with self.assertRaises(ValueError):
                module.safe_extract(archive, root / "out")

    def test_catalog_requires_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            asset = root / "sample.obj"
            asset.write_text("o sample")
            sidecar = {
                "assetId":"sample-obj", "assetType":"accessory", "name":"Sample",
                "sourceUrl":"https://example.org/sample", "creator":"Test creator",
                "licenseId":"CC0-1.0", "licenseUrl":"https://creativecommons.org/publicdomain/zero/1.0/",
                "redistributionAllowed":True, "modificationAllowed":True, "modificationAllowed":True
            }
            (root / "sample.obj.asset-source.json").write_text(json.dumps(sidecar))
            output = root / "catalog.json"
            self.assertEqual(module.scan(root, output), 0)
            catalog = json.loads(output.read_text())
            self.assertEqual(len(catalog["assets"]), 1)
            self.assertEqual(catalog["assets"][0]["curationStatus"], "READY_FOR_TECHNICAL_REVIEW")
            self.assertEqual(len(catalog["assets"][0]["sha256"]), 64)

    def test_non_commercial_license_requires_project_context(self):
        meta = {"licenseId":"CC-BY-NC-4.0","redistributionAllowed":True,"modificationAllowed":True,"attribution":"Creator"}
        self.assertEqual(module.license_status(meta), "HOLD_FOR_LICENSE_REVIEW")
        meta["projectUse"] = "non-commercial"
        self.assertEqual(module.license_status(meta), "READY_FOR_TECHNICAL_REVIEW")

    def test_no_derivatives_is_held_even_for_non_commercial_project(self):
        meta = {"licenseId":"CC-BY-NC-ND-4.0","redistributionAllowed":True,"modificationAllowed":False,"projectUse":"non-commercial","attribution":"Creator"}
        self.assertEqual(module.license_status(meta), "HOLD_FOR_LICENSE_REVIEW")

    def test_cc_by_requires_attribution(self):
        meta = {"licenseId":"CC-BY-4.0","redistributionAllowed":True,"modificationAllowed":True}
        self.assertEqual(module.license_status(meta), "HOLD_FOR_LICENSE_REVIEW")
        meta["attribution"] = "Creator"
        self.assertEqual(module.license_status(meta), "READY_FOR_TECHNICAL_REVIEW")

    def test_non_commercial_license_requires_project_context(self):
        meta = {"licenseId":"CC-BY-NC-4.0","redistributionAllowed":True,"modificationAllowed":True,"attribution":"Creator"}
        self.assertEqual(module.license_status(meta), "HOLD_FOR_LICENSE_REVIEW")
        meta["projectUse"] = "non-commercial"
        self.assertEqual(module.license_status(meta), "READY_FOR_TECHNICAL_REVIEW")

    def test_no_derivatives_is_held_even_for_non_commercial_project(self):
        meta = {"licenseId":"CC-BY-NC-ND-4.0","redistributionAllowed":True,"modificationAllowed":False,"projectUse":"non-commercial","attribution":"Creator"}
        self.assertEqual(module.license_status(meta), "HOLD_FOR_LICENSE_REVIEW")

    def test_cc_by_requires_attribution(self):
        meta = {"licenseId":"CC-BY-4.0","redistributionAllowed":True,"modificationAllowed":True}
        self.assertEqual(module.license_status(meta), "HOLD_FOR_LICENSE_REVIEW")
        meta["attribution"] = "Creator"
        self.assertEqual(module.license_status(meta), "READY_FOR_TECHNICAL_REVIEW")

if __name__ == "__main__":
    unittest.main()
