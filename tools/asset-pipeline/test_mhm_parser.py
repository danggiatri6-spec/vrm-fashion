import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("mhm_parser.py")
spec = importlib.util.spec_from_file_location("mhm_parser", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class MhmParserTests(unittest.TestCase):
    def write_recipe(self, root: Path, text: str) -> Path:
        source = root / "character.mhm"
        source.write_text(text, encoding="utf-8")
        return source

    def test_parses_complete_recipe_fields_and_asset_references(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.write_recipe(
                Path(tmp),
                "version v1.2.0\n"
                "name Anime Test Character\n"
                "modifier macrodetails/Gender 1.0\n"
                "modifier head/head-square 0.42\n"
                "eyes High-poly abc-123\n"
                "eyelashes Eyelashes01 def-456\n"
                "skeleton game_engine.mhskel\n"
                "skinMaterial skins/young_female/young_female.mhmat\n"
                "clothes shirt001 shirt-uuid\n"
                "clothesHideFaces True\n"
                "subdivide False\n"
                "camera 1.0 2.0 3.0\n",
            )
            result = module.parse_mhm(source)
            self.assertEqual(result["name"], "Anime Test Character")
            self.assertEqual(result["version"], "v1.2.0")
            self.assertEqual(result["modifierCount"], 2)
            self.assertEqual(result["assetReferenceCount"], 3)
            self.assertEqual(result["assetReferences"][0]["uuid"], "abc-123")
            self.assertEqual(result["skeleton"], "game_engine.mhskel")
            self.assertEqual(result["clothesHideFaces"], True)
            self.assertEqual(result["subdivide"], False)
            self.assertEqual(result["recipeCompleteness"], "RECIPE_FIELDS_PRESENT_REQUIRES_ASSET_RESOLUTION")

    def test_missing_external_asset_fields_are_not_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.write_recipe(Path(tmp), "modifier head/nose 0.5\n")
            result = module.parse_mhm(source)
            self.assertEqual(result["recipeCompleteness"], "REQUIRES_ASSET_RESOLUTION")
            self.assertEqual(len(result["issues"]), 2)

    def test_skin_material_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.write_recipe(
                Path(tmp),
                "skeleton default.mhskel\nskinMaterial ../../outside.mhmat\n",
            )
            with self.assertRaises(module.MhmError):
                module.parse_mhm(source)

    def test_windows_absolute_skeleton_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.write_recipe(
                Path(tmp),
                "skeleton C:\\rigs\\default.mhskel\n",
            )
            with self.assertRaises(module.MhmError):
                module.parse_mhm(source)

    def test_modifier_must_be_finite_numeric_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.write_recipe(
                Path(tmp), "modifier head/nose nan\n"
            )
            with self.assertRaises(module.MhmError):
                module.parse_mhm(source)

    def test_malformed_modifier_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.write_recipe(
                Path(tmp), "modifier head/nose not-a-number\n"
            )
            with self.assertRaises(module.MhmError):
                module.parse_mhm(source)

    def test_unknown_directives_are_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.write_recipe(
                Path(tmp), "futureFeature alpha beta\n"
            )
            result = module.parse_mhm(source)
            self.assertEqual(result["unknownDirectives"][0]["directive"], "futureFeature")

    def test_invalid_boolean_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.write_recipe(
                Path(tmp), "clothesHideFaces maybe\n"
            )
            with self.assertRaises(module.MhmError):
                module.parse_mhm(source)

    def test_symlinked_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = self.write_recipe(root, "name Original\n")
            link = root / "linked.mhm"
            link.symlink_to(source)
            with self.assertRaises(module.MhmError):
                module.parse_mhm(link)


if __name__ == "__main__":
    unittest.main()
