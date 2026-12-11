"""Tests for the non-destructive UV skin stylization MVP."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from skin_style_converter import ConversionError, convert_skin_texture


class SkinStyleConverterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "source.png"
        image = Image.new("RGBA", (16, 12))
        for y in range(12):
            for x in range(16):
                image.putpixel((x, y), (120 + x * 3, 80 + y * 4, 65, 100 + x))
        image.save(self.source)
        self.original_bytes = self.source.read_bytes()

    def tearDown(self):
        self.temp.cleanup()

    def test_writes_new_texture_and_provenance_sidecar(self):
        output = self.root / "anime.png"
        result = convert_skin_texture(
            self.source, output, source_map_type="ALBEDO", license_id="CC0-1.0"
        )
        sidecar = output.with_suffix(".png.style-conversion.json")
        self.assertTrue(output.is_file())
        self.assertTrue(sidecar.is_file())
        self.assertEqual(self.source.read_bytes(), self.original_bytes)
        self.assertEqual(result["output"]["status"], "GENERATED_REQUIRES_REVIEW")
        self.assertEqual(result["source"]["resolution"], [16, 12])
        self.assertEqual(result["output"]["resolution"], [16, 12])
        self.assertEqual(
            result["output"]["sha256"],
            hashlib.sha256(output.read_bytes()).hexdigest(),
        )
        self.assertFalse(result["provenance"]["derivativeRedistributionAllowed"])
        self.assertEqual(json.loads(sidecar.read_text())["algorithm"]["version"], "0.1.0")

    def test_palette_uses_requested_number_of_tonal_levels(self):
        output = self.root / "anime.png"
        convert_skin_texture(
            self.source, output, source_map_type="ALBEDO", levels=4, smoothing=0
        )
        with Image.open(output) as result:
            colors = result.convert("RGB")
            allowed = {
                round(round(value * 3 / 255) * 255 / 3)
                for value in range(256)
            }
            for channel in range(3):
                observed = {pixel[channel] for pixel in colors.getdata()}
                self.assertLessEqual(observed, allowed)

    def test_alpha_channel_is_preserved(self):
        output = self.root / "anime.png"
        convert_skin_texture(self.source, output, source_map_type="ALBEDO")
        with Image.open(output) as result:
            with Image.open(self.source) as source:
                self.assertEqual(
                    list(result.getchannel("A").getdata()),
                    list(source.getchannel("A").getdata()),
                )

    def test_baked_lighting_requires_explicit_opt_in(self):
        with self.assertRaisesRegex(ConversionError, "BAKED_LIGHTING"):
            convert_skin_texture(
                self.source,
                self.root / "anime.png",
                source_map_type="BAKED_LIGHTING",
            )

    def test_baked_lighting_opt_in_keeps_warning(self):
        result = convert_skin_texture(
            self.source,
            self.root / "anime.png",
            source_map_type="BAKED_LIGHTING",
            allow_baked_lighting=True,
        )
        self.assertTrue(any("lighting" in warning.lower() for warning in result["warnings"]))

    def test_mask_dimensions_must_match(self):
        mask = self.root / "mask.png"
        Image.new("L", (8, 8), 255).save(mask)
        with self.assertRaisesRegex(ConversionError, "dimensions"):
            convert_skin_texture(
                self.source, self.root / "anime.png", mask_path=mask
            )

    def test_mask_keeps_unselected_pixels_unchanged(self):
        mask = self.root / "mask.png"
        Image.new("L", (16, 12), 0).save(mask)
        output = self.root / "anime.png"
        convert_skin_texture(self.source, output, mask_path=mask)
        with Image.open(self.source) as source, Image.open(output) as result:
            self.assertEqual(source.getpixel((4, 4)), result.getpixel((4, 4)))

    def test_refuses_to_overwrite_source_or_existing_output(self):
        with self.assertRaisesRegex(ConversionError, "overwrite"):
            convert_skin_texture(self.source, self.source)
        output = self.root / "existing.png"
        output.write_bytes(b"existing")
        with self.assertRaisesRegex(ConversionError, "overwrite"):
            convert_skin_texture(self.source, output)

    def test_invalid_parameters_are_rejected(self):
        with self.assertRaisesRegex(ConversionError, "levels"):
            convert_skin_texture(self.source, self.root / "anime.png", levels=1)

    def test_non_png_is_rejected(self):
        jpg = self.root / "source.jpg"
        jpg.write_bytes(self.original_bytes)
        with self.assertRaisesRegex(ConversionError, "PNG"):
            convert_skin_texture(jpg, self.root / "anime.png")


if __name__ == "__main__":
    unittest.main()
