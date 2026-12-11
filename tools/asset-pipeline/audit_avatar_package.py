#!/usr/bin/env python3
"""Inventory a locally acquired avatar source package without approving it.

The report is deliberately evidence-only: filenames/extensions cannot prove UV,
rig, morph, license, or redistribution compatibility. Manual DCC review is required.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

CATEGORIES = {
    "geometry": {".obj", ".fbx", ".glb", ".gltf", ".blend", ".dae", ".ply", ".stl"},
    "textures": {".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".exr", ".webp"},
    "rig_or_morph_sources": {".mhx2", ".mhskel", ".target", ".json", ".bvh"},
    "clothing_or_hair_sources": {".mhclo", ".mhmat", ".mhx", ".obj", ".fbx", ".glb", ".gltf"},
    "license_documents": {".txt", ".md", ".html", ".pdf", ".odt"},
}
LICENSE_NAMES = ("license", "licence", "copying", "credits", "attribution", "readme")
MAX_FILES = 100_000
MAX_BYTES = 20 * 1024**3

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def inspect_package(root: Path) -> dict:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("package path must be a directory")
    files = []
    total = 0
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"symlink is not allowed in source package: {path}")
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        size = path.stat().st_size
        total += size
        if len(files) >= MAX_FILES:
            raise ValueError(f"package exceeds {MAX_FILES} files")
        if total > MAX_BYTES:
            raise ValueError(f"package exceeds {MAX_BYTES} bytes")
        suffix = path.suffix.lower()
        name = path.name.lower()
        categories = [key for key, extensions in CATEGORIES.items() if suffix in extensions]
        if any(token in name for token in LICENSE_NAMES):
            if "license_documents" not in categories:
                categories.append("license_documents")
        files.append({
            "path": rel,
            "size": size,
            "sha256": digest(path),
            "extension": suffix,
            "categories": categories,
        })

    counts = Counter(item["extension"] or "[no extension]" for item in files)
    category_counts = Counter(category for item in files for category in item["categories"])
    # Presence is only a search hint. It is never a pass/fail claim about the content.
    evidence = {
        "geometryFilesPresent": category_counts["geometry"] > 0,
        "textureFilesPresent": category_counts["textures"] > 0,
        "licenseDocumentNamePresent": any(
            any(token in Path(item["path"]).name.lower() for token in LICENSE_NAMES)
            for item in files
        ),
        "makehumanMorphTargetFilesPresent": category_counts["rig_or_morph_sources"] > 0,
        "makehumanWearableDescriptorFilesPresent": category_counts["clothing_or_hair_sources"] > 0,
    }
    return {
        "reportSchemaVersion": "1.0.0",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "packageRootName": root.name,
        "fileCount": len(files),
        "totalBytes": total,
        "extensionCounts": dict(sorted(counts.items())),
        "categoryCounts": dict(sorted(category_counts.items())),
        "evidenceHints": evidence,
        "validationStatus": "INCOMPLETE_REQUIRES_MANUAL_REVIEW",
        "limitations": [
            "A file extension or filename does not prove that a mesh, UV set, rig, morph, texture, or wearable is valid.",
            "The scanner does not parse Blender, FBX, GLB, OBJ, MHCLO, MHMAT, TARGET, or PDF contents.",
            "A license document's presence does not prove that every package component is covered by that license.",
            "No redistribution or canonical-avatar approval is granted by this report.",
        ],
        "files": files,
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="directory containing the lawfully acquired source package")
    parser.add_argument("--output", type=Path, default=Path("avatar-package-audit.json"))
    args = parser.parse_args()
    report = inspect_package(args.package)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    print(f"Inventoried {report['fileCount']} files ({report['totalBytes']} bytes).")
    print(f"Status: {report['validationStatus']} — manual technical and license review is mandatory.")
    print(f"Report: {args.output}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
