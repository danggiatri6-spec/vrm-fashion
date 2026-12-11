#!/usr/bin/env python3
"""Non-destructive, UV-space realistic-to-anime skin texture prototype.

This is a deterministic image-processing MVP, not albedo reconstruction or AI
inpainting. It writes a new PNG and a provenance sidecar; it never edits input.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageEnhance, ImageFilter
except ImportError as exc:  # pragma: no cover - exercised by CLI environment
    raise SystemExit(
        "Pillow is required. Install it with: python -m pip install Pillow"
    ) from exc


ALGORITHM_ID = "vf-skin-anime-stylize"
ALGORITHM_VERSION = "0.1.0"
SOURCE_MAP_TYPES = {"ALBEDO", "BAKED_LIGHTING", "UNKNOWN"}


class ConversionError(ValueError):
    """Raised when conversion inputs or options are unsafe or inconsistent."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_paths(source: Path, output: Path, sidecar: Path) -> None:
    source_resolved = source.resolve()
    output_resolved = output.resolve()
    sidecar_resolved = sidecar.resolve()
    if source_resolved == output_resolved or source_resolved == sidecar_resolved:
        raise ConversionError("output and sidecar must not overwrite the source")
    if output_resolved == sidecar_resolved:
        raise ConversionError("output texture and sidecar paths must be different")
    if not source.is_file():
        raise ConversionError(f"source texture does not exist: {source}")
    if source.is_symlink():
        raise ConversionError("source texture symlinks are not accepted")
    if output.exists() or sidecar.exists():
        raise ConversionError("refusing to overwrite an existing output or sidecar")


def _quantize_rgb(image: Image.Image, levels: int) -> Image.Image:
    """Quantize RGB channels to exactly the requested number of tonal levels."""
    lookup = [
        round(round(value * (levels - 1) / 255) * 255 / (levels - 1))
        for value in range(256)
    ]
    return image.convert("RGB").point(lookup * 3)


def _blend_with_mask(
    original: Image.Image, stylized: Image.Image, mask: Image.Image | None
) -> Image.Image:
    if mask is None:
        return stylized
    if mask.size != original.size:
        raise ConversionError("mask dimensions must exactly match source texture")
    return Image.composite(stylized, original, mask.convert("L"))


def convert_skin_texture(
    source: Path,
    output: Path,
    *,
    source_map_type: str = "UNKNOWN",
    levels: int = 6,
    smoothing: float = 1.2,
    saturation: float = 0.92,
    contrast: float = 1.04,
    mask_path: Path | None = None,
    license_id: str = "UNKNOWN",
    allow_baked_lighting: bool = False,
) -> dict[str, Any]:
    """Create a stylized PNG plus a sidecar manifest and return the manifest."""
    source = Path(source)
    output = Path(output)
    sidecar = output.with_suffix(output.suffix + ".style-conversion.json")
    _validate_paths(source, output, sidecar)

    if source.suffix.lower() != ".png" or output.suffix.lower() != ".png":
        raise ConversionError("MVP supports PNG source and output files only")
    if source_map_type not in SOURCE_MAP_TYPES:
        raise ConversionError(f"source_map_type must be one of {sorted(SOURCE_MAP_TYPES)}")
    if source_map_type == "BAKED_LIGHTING" and not allow_baked_lighting:
        raise ConversionError(
            "source is marked BAKED_LIGHTING; pass allow_baked_lighting=True "
            "to stylize with an explicit warning"
        )
    if not 2 <= levels <= 16:
        raise ConversionError("levels must be between 2 and 16")
    if not 0 <= smoothing <= 8:
        raise ConversionError("smoothing must be between 0 and 8")
    if not 0.0 <= saturation <= 2.0:
        raise ConversionError("saturation must be between 0 and 2")
    if 0.25 <= contrast <= 2.0:
        pass
    else:
        raise ConversionError("contrast must be between 0.25 and 2")
    if not isinstance(license_id, str) or not license_id.strip():
        raise ConversionError("license_id must be a non-empty string")

    mask = None
    if mask_path is not None:
        mask_path = Path(mask_path)
        if not mask_path.is_file() or mask_path.is_symlink():
            raise ConversionError("mask must be an existing regular file, not a symlink")
        if mask_path.resolve() in {source.resolve(), output.resolve()}:
            raise ConversionError("mask must be a separate file")
        with Image.open(mask_path) as mask_image:
            mask = mask_image.convert("L").copy()

    with Image.open(source) as opened:
        opened.verify()
    with Image.open(source) as opened:
        original = opened.convert("RGBA")
    if mask is not None and mask.size != original.size:
        raise ConversionError("mask dimensions must exactly match source texture")

    rgb = original.convert("RGB")
    smoothed = rgb.filter(ImageFilter.GaussianBlur(radius=smoothing)) if smoothing else rgb
    color_adjusted = ImageEnhance.Color(smoothed).enhance(saturation)
    contrast_adjusted = ImageEnhance.Contrast(color_adjusted).enhance(contrast)
    stylized = _quantize_rgb(contrast_adjusted, levels)
    stylized = _blend_with_mask(rgb, stylized, mask).convert("RGBA")
    stylized.putalpha(original.getchannel("A"))

    output.parent.mkdir(parents=True, exist_ok=True)
    stylized.save(output, format="PNG", optimize=True)

    warnings = [
        "This is a stylization filter, not physically correct albedo recovery.",
        "Baked shadows, highlights, tattoos and makeup may remain in the output.",
        "UV seam quality and semantic skin coverage require visual review in 3D.",
        "Generated derivatives inherit source license restrictions; redistribution is not approved by this tool.",
    ]
    if source_map_type in {"BAKED_LIGHTING", "UNKNOWN"}:
        warnings.append(
            "Source lighting classification is not ALBEDO; inspect baked illumination manually."
        )
    if mask is not None:
        warnings.append(
            "The supplied mask controls where stylization is applied; its semantic correctness is unverified."
        )

    manifest: dict[str, Any] = {
        "schemaVersion": 1,
        "conversionId": f"{source.stem}-anime-variant",
        "algorithm": {"id": ALGORITHM_ID, "version": ALGORITHM_VERSION},
        "source": {
            "file": source.name,
            "sha256": sha256_file(source),
            "mapType": source_map_type,
            "resolution": list(original.size),
            "colorSpace": "sRGB_assumed",
            "licenseId": license_id,
        },
        "output": {
            "file": output.name,
            "sha256": sha256_file(output),
            "resolution": list(stylized.size),
            "colorSpace": "sRGB",
            "status": "GENERATED_REQUIRES_REVIEW",
        },
        "parameters": {
            "levels": levels,
            "smoothingRadius": smoothing,
            "saturation": saturation,
            "contrast": contrast,
            "maskFile": mask_path.name if mask_path else None,
        },
        "materialRecommendation": {
            "workflow": "VRM_MTOON",
            "baseColorIsTextureOnly": True,
            "shadeAndRimAreMaterialParameters": True,
        },
        "provenance": {
            "licenseId": license_id,
            "sourceLicenseReviewed": False,
            "derivativeRedistributionAllowed": False,
        },
        "warnings": warnings,
    }
    sidecar.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--source-map-type", choices=sorted(SOURCE_MAP_TYPES), default="UNKNOWN"
    )
    parser.add_argument("--allow-baked-lighting", action="store_true")
    parser.add_argument("--levels", type=int, default=6)
    parser.add_argument("--smoothing", type=float, default=1.2)
    parser.add_argument("--saturation", type=float, default=0.92)
    parser.add_argument("--contrast", type=float, default=1.04)
    parser.add_argument("--mask", type=Path)
    parser.add_argument("--license-id", default="UNKNOWN")
    parser.add_argument("--json", action="store_true", help="print the sidecar JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = convert_skin_texture(
            args.source,
            args.output,
            source_map_type=args.source_map_type,
            levels=args.levels,
            smoothing=args.smoothing,
            saturation=args.saturation,
            contrast=args.contrast,
            mask_path=args.mask,
            license_id=args.license_id,
            allow_baked_lighting=args.allow_baked_lighting,
        )
    except (ConversionError, OSError) as exc:
        raise SystemExit(f"conversion failed: {exc}") from exc
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Created: {args.output}")
        print(f"Sidecar: {args.output.with_suffix(args.output.suffix + '.style-conversion.json')}")
        print("Status: GENERATED_REQUIRES_REVIEW")
        for warning in result["warnings"]:
            print(f"WARNING: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
