import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("mhclo_parser.py")
spec = importlib.util.spec_from_file_location("mhclo_parser", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class MhcloParserTests(unittest.TestCase):
    def make_asset(self, root: Path, text: str):
        (root / "shirt.obj").write_text("o shirt\nv 0 0 0\n", encoding="utf-8")
        (root / "shirt.mhmat").write_text("# material\n", encoding="utf-8")
        source = root / "shirt.mhclo"
        source.write_text(text, encoding="utf-8")
        return source

    def test_parses_exact_weighted_maps_and_delete_ranges(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = self.make_asset(
                root,
                "# MHCLO asset\n"
                "# author: Example Author\n"
                "# license: CC0\n"
                "name Shirt Long Sleeve\n"
                "uuid abc-123\n"
                "obj_file shirt.obj\n"
                "material shirt.mhmat\n"
                "verts 0\n"
                "12\n"
                "1 2 3 0.2 0.3 0.5 0.01 0.02 0.03\n"
                "\n"
                "delete_verts\n"
                "10 - 12 20 25 - 26\n"
            )
            result = module.parse_mhclo(source)
            self.assertEqual(result["vertexMappingCount"], 2)
            self.assertEqual(result["vertexMappings"][0]["baseVertices"], [12])
            self.assertEqual(result["vertexMappings"][1]["baseVertices"], [1, 2, 3])
            self.assertEqual(result["vertexMappings"][1]["offset"], [0.01, -0.03, 0.02])
            self.assertEqual(result["deleteVertexIndices"], [10, 11, 12, 20, 25, 26])
            self.assertEqual(result["metadata"]["name"], "Shirt Long Sleeve")
            self.assertEqual(result["licenseReview"]["declaredLicense"], "CC0-1.0")
            self.assertEqual(result["licenseReview"]["status"], "DECLARED_UNVERIFIED")

    def test_missing_license_stays_on_hold(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.make_asset(Path(tmp), "obj_file shirt.obj\n")
            result = module.parse_mhclo(source)
            self.assertEqual(result["licenseReview"]["status"], "HOLD_FOR_LICENSE_REVIEW")

    def test_legacy_license_comment_is_preserved_but_not_auto_approved(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.make_asset(
                Path(tmp),
                "# Copyright MakeHuman Team; released as CC0 in 2020\n"
                "obj_file shirt.obj\n",
            )
            result = module.parse_mhclo(source)
            self.assertEqual(result["licenseReview"]["status"], "HOLD_FOR_LICENSE_REVIEW")
            self.assertTrue(result["metadata"]["licenseCommentLines"])

    def test_vertex_bone_weights_declaration_is_kept_as_hint(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.make_asset(
                Path(tmp),
                "obj_file shirt.obj\nvertexboneweights_file missing-custom.mhw\n",
            )
            result = module.parse_mhclo(source)
            self.assertEqual(
                result["references"]["vertexBoneWeights"]["resolution"],
                "MPFB_DERIVES_FILENAME_BY_CONVENTION",
            )

    def test_license_parser_does_not_infer_from_unrelated_by_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.make_asset(
                Path(tmp),
                "# author: Created by Example\n"
                "# license: custom license by author\n"
                "obj_file shirt.obj\n",
            )
            result = module.parse_mhclo(source)
            self.assertEqual(
                result["licenseReview"]["status"], "HOLD_FOR_LICENSE_REVIEW"
            )

    def test_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = self.make_asset(root, "obj_file ../outside.obj\n")
            with self.assertRaises(module.MhcloError):
                module.parse_mhclo(source)

    def test_absolute_windows_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = self.make_asset(root, "obj_file C:\\temp\\shirt.obj\n")
            with self.assertRaises(module.MhcloError):
                module.parse_mhclo(source)

    def test_symlink_reference_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = self.make_asset(root, "obj_file linked.obj\n")
            (root / "linked.obj").symlink_to(root / "shirt.obj")
            with self.assertRaises(module.MhcloError):
                module.parse_mhclo(source)

    def test_malformed_vertex_mapping_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.make_asset(
                Path(tmp), "obj_file shirt.obj\nverts 0\n1 2 3\n"
            )
            with self.assertRaises(module.MhcloError):
                module.parse_mhclo(source)

    def test_extra_weighted_mapping_fields_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.make_asset(
                Path(tmp),
                "obj_file shirt.obj\nverts 0\n1 2 3 0.2 0.3 0.5 0 0 0 ignored-extra\n",
            )
            result = module.parse_mhclo(source)
            self.assertEqual(result["vertexMappingCount"], 1)
            self.assertEqual(result["vertexMappings"][0]["baseVertices"], [1, 2, 3])

    def test_source_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = self.make_asset(root, "obj_file shirt.obj\n")
            link = root / "linked.mhclo"
            link.symlink_to(source)
            with self.assertRaises(module.MhcloError):
                module.parse_mhclo(link)

    def test_obj_file_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "empty.mhclo"
            source.write_text("name Empty\n", encoding="utf-8")
            with self.assertRaises(module.MhcloError):
                module.parse_mhclo(source)


if __name__ == "__main__":
    unittest.main()
