#!/usr/bin/env python3
"""Compose selected validated UV region masks into one grayscale influence mask."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops

try:
    from uv_region_mask_validate import sha256_file, validate_package
except ImportError:
    from .uv_region_mask_validate import sha256_file, validate_package


class ComposeError(Exception):
    pass


def compose_masks(package: Path, output: Path, regions: list[str]) -> dict[str, Any]:
    package = Path(package)
    output = Path(output)
    if not regions or any(not isinstance(region, str) or not region.strip() for region in regions):
        raise ComposeError("select at least one non-empty region ID")
    if len(set(regions)) != len(regions):
        raise ComposeError("region IDs must be unique")
    if output.suffix.lower() != ".png":
        raise ComposeError("composite output must use .png")
    sidecar = output.with_suffix(output.suffix + ".uv-mask.json")
    if output.exists() or output.is_symlink() or sidecar.exists() or sidecar.is_symlink():
        raise ComposeError("refusing to overwrite existing output or sidecar")
    validation = validate_package(package)
    if not validation["valid"]:
        raise ComposeError("UV mask package failed validation: " + "; ".join(validation["issues"]))
    manifest = json.loads((package / "uv-regions.json").read_text(encoding="utf-8"))
    entries = {entry["regionId"]: entry for entry in manifest["regions"]}
    missing = set(regions) - set(entries)
    if missing:
        raise ComposeError("selected region mask(s) missing: " + ", ".join(sorted(missing)))

    composite: Image.Image | None = None
    selected: list[dict[str, str]] = []
    for region in regions:
        entry = entries[region]
        mask_path = package / entry["file"]
        with Image.open(mask_path) as opened:
            current = opened.copy()
        composite = current if composite is None else ImageChops.lighter(composite, current)
        selected.append({
            "regionId": region,
            "file": entry["file"],
            "sha256": entry["sha256"],
        })
    assert composite is not None
    output.parent.mkdir(parents=True, exist_ok=True)
    composite.save(output, format="PNG", optimize=True)
    result = {
        "schemaVersion": 1,
        "operation": "MAX_COMPOSITE_UV_REGION_MASKS",
        "maskSetId": manifest["maskSetId"],
        "bodyProfileId": manifest["bodyProfileId"],
        "bodyProfileVersion": manifest["bodyProfileVersion"],
        "uvProfileId": manifest["uvProfileId"],
        "uvProfileVersion": manifest["uvProfileVersion"],
        "resolution": list(composite.size),
        "selectedRegions": selected,
        "output": {
            "file": output.name,
            "sha256": sha256_file(output),
            "channel": "8-bit-grayscale",
        },
        "reviewStatus": "GENERATED_REQUIRES_REVIEW",
        "semanticReviewGranted": False,
        "licenseId": manifest["provenance"]["licenseId"],
        "derivativeRedistributionAllowed": False,
        "warnings": [
            "Composite is the per-pixel maximum of selected masks; it does not alter their semantic meaning.",
            "Confirm the selected regions on the matching mesh/UV profile before using the result.",
            "Source license and redistribution restrictions remain applicable.",
        ],
    }
    sidecar.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--regions", required=True, help="comma-separated region IDs")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = compose_masks(args.package, args.output, [v.strip() for v in args.regions.split(",") if v.strip()])
    except (ComposeError, OSError, ValueError) as exc:
        raise SystemExit(f"mask composition failed: {exc}") from exc
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Created: {args.output}")
        print(f"Sidecar: {args.output.with_suffix(args.output.suffix + '.uv-mask.json')}")
        print("Status: GENERATED_REQUIRES_REVIEW")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
