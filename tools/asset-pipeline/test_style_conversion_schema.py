"""Guard the style-conversion manifest contract without optional dependencies."""
import json
import unittest
from pathlib import Path

SCHEMA_PATH = (
    Path(__file__).resolve().parents[2]
    / "assets"
    / "catalog"
    / "style-conversion-profile.schema.json"
)


class StyleConversionSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    def test_schema_is_draft_2020_12_and_closed_to_unknown_fields(self):
        self.assertEqual(
            self.schema["$schema"],
            "https://json-schema.org/draft/2020-12/schema",
        )
        self.assertEqual(self.schema["type"], "object")
        self.assertFalse(self.schema["additionalProperties"])

    def test_conversion_is_realistic_to_anime_only(self):
        props = self.schema["properties"]
        self.assertEqual(props["sourceStyle"]["const"], "realistic")
        self.assertEqual(props["targetStyle"]["const"], "anime")
        self.assertEqual(
            set(props["conversionLevel"]["enum"]),
            {
                "MATERIAL_ONLY",
                "SAME_TOPOLOGY_MORPH",
                "COMPONENT_REPLACEMENT",
            },
        )

    def test_same_mesh_evidence_is_required(self):
        body = self.schema["properties"]["canonicalBody"]
        self.assertIn("sameMeshValidated", body["required"])
        self.assertIn("uvCoordinateHash", body["required"])
        self.assertIn("skinWeightHash", body["required"])
        self.assertIn("topologyFingerprint", body["required"])

    def test_generated_assets_require_review_state(self):
        review = self.schema["properties"]["review"]["properties"]["status"]
        self.assertIn("GENERATED_REQUIRES_REVIEW", review["enum"])
        self.assertIn("LICENSE_REVIEW_HOLD", review["enum"])
        self.assertIn("APPROVED_FOR_PROJECT_USE", review["enum"])

    def test_source_and_output_basecolor_are_srgb(self):
        props = self.schema["properties"]
        self.assertEqual(props["sourceSkin"]["properties"]["colorSpace"]["const"], "sRGB")
        self.assertEqual(props["outputSkin"]["properties"]["colorSpace"]["const"], "sRGB")


if __name__ == "__main__":
    unittest.main()
