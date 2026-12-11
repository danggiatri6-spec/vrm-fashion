#!/usr/bin/env python3
"""Inspect an avatar source file in Blender and emit technical evidence JSON.

Run with:
  blender --background --python inspect_avatar_blender.py -- input.glb report.json
Supported inputs: .blend, .glb, .gltf, .fbx, .obj. This is evidence collection,
not a license review or canonical-avatar approval.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def topology_fingerprint(vertex_count, edges, polygons):
    """Hash indexed connectivity only; vertex positions and UVs are excluded."""
    normalized_edges = sorted(tuple(sorted((int(a), int(b)))) for a, b in edges)
    normalized_faces = []
    for polygon in polygons:
        face = tuple(int(v) for v in polygon)
        if face:
            rotations = [face[i:] + face[:i] for i in range(len(face))]
            reverse = tuple(reversed(face))
            rotations.extend(reverse[i:] + reverse[:i] for i in range(len(reverse)))
            normalized_faces.append(min(rotations))
    payload = {
        "vertexCount": int(vertex_count),
        "edges": normalized_edges,
        "faces": sorted(normalized_faces),
    }
    encoded = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def finite_bounds(values):
    values = [float(value) for value in values]
    if not values:
        return None
    return {"min": min(values), "max": max(values)}


def file_sha256(path):
    hasher = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def _mesh_report(obj):
    mesh = obj.data
    edges = [(edge.vertices[0], edge.vertices[1]) for edge in mesh.edges]
    polygons = [tuple(poly.vertices) for poly in mesh.polygons]
    uv_sets = []
    for layer in mesh.uv_layers:
        coords = [(float(loop.uv.x), float(loop.uv.y)) for loop in layer.data]
        uv_sets.append({
            "name": layer.name,
            "loopCount": len(coords),
            "uBounds": finite_bounds([uv[0] for uv in coords]),
            "vBounds": finite_bounds([uv[1] for uv in coords]),
            "outsideUnitSquareCount": sum(
                1 for u, v in coords
                if u < -1e-6 or u > 1.000001 or v < -1e-6 or v > 1.000001
            ),
        })

    group_indices = {group.index for group in obj.vertex_groups}
    weighted_vertices = 0
    total_assignments = 0
    for vertex in mesh.vertices:
        assignments = [
            item for item in vertex.groups
            if item.weight > 1e-8 and item.group in group_indices
        ]
        if assignments:
            weighted_vertices += 1
            total_assignments += len(assignments)

    shape_keys = []
    if mesh.shape_keys:
        shape_keys = [
            {
                "name": key.name,
                "value": float(key.value),
                "sliderMin": float(key.slider_min),
                "sliderMax": float(key.slider_max),
            }
            for key in mesh.shape_keys.key_blocks
        ]

    materials = []
    for slot in obj.material_slots:
        material = slot.material
        if material is None:
            materials.append({"name": None, "nodesEnabled": False, "imageTextures": []})
            continue
        image_names = []
        if material.use_nodes and material.node_tree:
            for node in material.node_tree.nodes:
                if node.type == "TEX_IMAGE" and node.image:
                    image_names.append(node.image.name)
        materials.append({
            "name": material.name,
            "nodesEnabled": bool(material.use_nodes),
            "imageTextures": sorted(set(image_names)),
        })

    armature_modifiers = []
    other_modifiers = []
    for modifier in obj.modifiers:
        entry = {"name": modifier.name, "type": modifier.type}
        if modifier.type == "ARMATURE":
            entry["armatureObject"] = modifier.object.name if modifier.object else None
            armature_modifiers.append(entry)
        else:
            other_modifiers.append(entry)

    return {
        "objectName": obj.name,
        "meshName": mesh.name,
        "meshDataUserCount": int(mesh.users),
        "vertexCount": len(mesh.vertices),
        "edgeCount": len(mesh.edges),
        "polygonCount": len(mesh.polygons),
        "triangleCount": sum(max(0, len(poly.vertices) - 2) for poly in mesh.polygons),
        "zeroGeometryAreaFaceCount": sum(
            1 for poly in mesh.polygons if poly.area <= 1e-12
        ),
        "topologyFingerprint": topology_fingerprint(len(mesh.vertices), edges, polygons),
        "uvLayerCount": len(uv_sets),
        "uvSets": uv_sets,
        "shapeKeys": shape_keys,
        "shapeKeyCount": len(shape_keys),
        "vertexGroupCount": len(obj.vertex_groups),
        "weightEvidence": {
            "weightedVertexCount": weighted_vertices,
            "unweightedVertexCount": len(mesh.vertices) - weighted_vertices,
            "weightAssignmentCount": total_assignments,
        },
        "armatureModifiers": armature_modifiers,
        "otherModifiers": other_modifiers,
        "materialSlots": materials,
    }


def _import_source(bpy, source, suffix):
    if suffix == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(source))
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if suffix in {".glb", ".gltf"}:
        operator = getattr(bpy.ops.import_scene, "gltf", None)
        if operator is None:
            raise RuntimeError(
                "glTF importer is unavailable; enable/install Blender's glTF 2.0 importer"
            )
        operator(filepath=str(source))
    elif suffix == ".fbx":
        operator = getattr(bpy.ops.import_scene, "fbx", None)
        if operator is None:
            raise RuntimeError("FBX importer is unavailable in this Blender installation")
        operator(filepath=str(source))
    elif suffix == ".obj":
        if hasattr(bpy.ops.wm, "obj_import"):
            bpy.ops.wm.obj_import(filepath=str(source))
        else:
            operator = getattr(bpy.ops.import_scene, "obj", None)
            if operator is None:
                raise RuntimeError("OBJ importer is unavailable in this Blender installation")
            operator(filepath=str(source))
    else:
        raise ValueError(f"Unsupported input format: {suffix}")


def inspect_scene(source_path):
    try:
        import bpy
    except ImportError as exc:
        raise RuntimeError(
            "This script must run inside Blender's Python environment"
        ) from exc

    source = Path(source_path).resolve(strict=True)
    _import_source(bpy, source, source.suffix.lower())

    scene = bpy.context.scene
    mesh_objects = [obj for obj in scene.objects if obj.type == "MESH"]
    meshes = [_mesh_report(obj) for obj in mesh_objects]
    armatures = []
    for obj in scene.objects:
        if obj.type != "ARMATURE":
            continue
        armatures.append({
            "objectName": obj.name,
            "boneCount": len(obj.data.bones),
            "bones": [
                {
                    "name": bone.name,
                    "parent": bone.parent.name if bone.parent else None,
                    "deform": bool(bone.use_deform),
                }
                for bone in obj.data.bones
            ],
        })

    return {
        "reportSchemaVersion": "1.1.0",
        "sourceFile": source.name,
        "sourceSha256": file_sha256(source),
        "blenderVersion": bpy.app.version_string,
        "sceneName": scene.name,
        "meshObjectCount": len(meshes),
        "armatureCount": len(armatures),
        "meshes": meshes,
        "armatures": armatures,
        "cameraCount": sum(1 for obj in scene.objects if obj.type == "CAMERA"),
        "lightCount": sum(1 for obj in scene.objects if obj.type == "LIGHT"),
        "validationStatus": "TECHNICAL_EVIDENCE_COLLECTED_REQUIRES_REVIEW",
        "limitations": [
            "This report does not establish licensing, redistribution rights, authorship, or provenance.",
            "Topology fingerprints depend on vertex indexing and connectivity; equivalent remeshed meshes will differ.",
            "UV bounds and counts do not prove semantic body-part coverage, seam quality, or texture correctness.",
            "Weight counts and armature modifier references do not prove deformation quality or valid humanoid mapping.",
            "Shape-key names are inventoried but their semantic meaning and visual quality are not inferred.",
            "Material image nodes are inventoried; shader correctness and PBR/MToon suitability require visual review.",
            "No canonical-avatar approval is granted by this report.",
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    report = inspect_scene(args.source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\\n",
        encoding="utf-8",
    )
    print(
        f"Inspected {report['meshObjectCount']} mesh objects "
        f"and {report['armatureCount']} armatures."
    )
    print(f"Status: {report['validationStatus']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
