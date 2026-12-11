#!/usr/bin/env python3
"""Curate local 3D assets into a license-aware VRM Fashion library.

This tool never scrapes providers or bypasses authentication. Put legally obtained
source files in --input, add a .asset-source.json sidecar, then run scan.
"""
from __future__ import annotations
import argparse, hashlib, json, mimetypes, os, re, sys, zipfile
from datetime import datetime, timezone
from pathlib import Path

ALLOWED = {".glb", ".gltf", ".fbx", ".obj", ".mtl", ".blend", ".png", ".jpg", ".jpeg", ".webp", ".tga", ".exr", ".hdr", ".zip"}
REQUIRED = ("assetId", "assetType", "name", "sourceUrl", "creator", "licenseId", "licenseUrl", "redistributionAllowed", "modificationAllowed")
LICENSES = {"CC0-1.0", "CC-BY-4.0", "CC-BY-3.0", "CC-BY-SA-4.0", "CC-BY-NC-4.0", "CC-BY-NC-SA-4.0", "CC-BY-ND-4.0", "CC-BY-NC-ND-4.0", "GPL-3.0", "AGPL-3.0", "CUSTOM", "UNKNOWN"}

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def license_status(meta: dict) -> str:
    """Conservative distribution gate; never infer permissions from a free-download label."""
    license_id = str(meta.get("licenseId", "UNKNOWN")).upper()
    if license_id not in LICENSES:
        raise ValueError(f"licenseId must be one of {sorted(LICENSES)}")
    if license_id in {"UNKNOWN", "CUSTOM"}:
        return "HOLD_FOR_LICENSE_REVIEW"
    if license_id.endswith("-ND-4.0") or "-ND-" in license_id:
        return "HOLD_FOR_LICENSE_REVIEW"
    if meta.get("redistributionAllowed") is not True:
        return "HOLD_FOR_LICENSE_REVIEW"
    if meta.get("modificationAllowed") is not True:
        return "HOLD_FOR_LICENSE_REVIEW"
    if "-NC-" in license_id and meta.get("projectUse") != "non-commercial":
        return "HOLD_FOR_LICENSE_REVIEW"
    if license_id.startswith("CC-BY") and not str(meta.get("attribution", "")).strip():
        return "HOLD_FOR_LICENSE_REVIEW"
    return "READY_FOR_TECHNICAL_REVIEW"

def license_status(meta: dict) -> str:
    """Conservative distribution gate; never infer permissions from a free-download label."""
    license_id = str(meta.get("licenseId", "UNKNOWN")).upper()
    if license_id not in LICENSES:
        raise ValueError(f"licenseId must be one of {sorted(LICENSES)}")
    if license_id in {"UNKNOWN", "CUSTOM"} or "-ND-" in license_id:
        return "HOLD_FOR_LICENSE_REVIEW"
    if meta.get("redistributionAllowed") is not True or meta.get("modificationAllowed") is not True:
        return "HOLD_FOR_LICENSE_REVIEW"
    if "-NC-" in license_id and meta.get("projectUse") != "non-commercial":
        return "HOLD_FOR_LICENSE_REVIEW"
    if license_id.startswith("CC-BY") and not str(meta.get("attribution", "")).strip():
        return "HOLD_FOR_LICENSE_REVIEW"
    return "READY_FOR_TECHNICAL_REVIEW"

def safe_extract(zip_path: Path, target: Path) -> None:
    """Extract a ZIP without path traversal, symlinks, or ZIP bomb surprises."""
    max_files, max_total, max_ratio = 20000, 8 * 1024**3, 200
    target.mkdir(parents=True, exist_ok=True)
    total = 0
    with zipfile.ZipFile(zip_path) as z:
        infos = z.infolist()
        if len(infos) > max_files:
            raise ValueError("archive contains too many files")
        for info in infos:
            name = info.filename.replace("\\", "/")
            p = Path(name)
            if p.is_absolute() or ".." in p.parts or (p.parts and ":" in p.parts[0]):
                raise ValueError(f"unsafe archive path: {name}")
            mode = (info.external_attr >> 16) & 0xFFFF
            if mode and (mode & 0o170000) == 0o120000:
                raise ValueError(f"symlink not allowed: {name}")
            total += info.file_size
            if total > max_total:
                raise ValueError("archive expands beyond 8 GiB limit")
            if info.file_size > 1024 * 1024 and info.compress_size and info.file_size / info.compress_size > max_ratio:
                raise ValueError(f"suspicious compression ratio: {name}")
        z.extractall(target)

def scan(root: Path, output: Path) -> int:
    records, errors = [], []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.name == ".asset-source.json":
            continue
        if path.suffix.lower() not in ALLOWED:
            continue
        sidecar = path.with_name(path.name + ".asset-source.json")
        if not sidecar.exists():
            errors.append(f"{path}: missing {sidecar.name}")
            continue
        try:
            meta = json.loads(sidecar.read_text(encoding="utf-8"))
            missing = [k for k in REQUIRED if not meta.get(k)]
            if missing:
                raise ValueError("missing fields: " + ", ".join(missing))
            status = license_status(meta)
            records.append({
                **meta,
                "file": path.relative_to(root).as_posix(),
                "format": path.suffix.lower().lstrip("."),
                "mimeType": mimetypes.guess_type(path.name)[0] or "application/octet-stream",
                "fileSize": path.stat().st_size,
                "sha256": sha256(path),
                "retrievedAt": meta.get("retrievedAt") or datetime.now(timezone.utc).isoformat(),
                "curationStatus": status
            })
        except Exception as exc:
            errors.append(f"{path}: {exc}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"schemaVersion":"1.0.0","generatedAt":datetime.now(timezone.utc).isoformat(),"assets":records,"errors":errors},indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Indexed {len(records)} assets; {len(errors)} issue(s). Output: {output}")
    for e in errors: print("ERROR:",e,file=sys.stderr)
    return 1 if errors else 0

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    s=sub.add_parser("scan",help="validate sidecars and create a hashed asset catalog")
    s.add_argument("--input",type=Path,required=True)
    s.add_argument("--output",type=Path,default=Path("assets/catalog/generated-assets.json"))
    e=sub.add_parser("extract-zip",help="safely extract a legally obtained ZIP archive")
    e.add_argument("archive",type=Path); e.add_argument("--to",type=Path,required=True)
    args=p.parse_args()
    if args.command=="scan": return scan(args.input,args.output)
    safe_extract(args.archive,args.to); print(f"Extracted to {args.to}"); return 0
if __name__=="__main__": raise SystemExit(main())
