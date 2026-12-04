"""Mesh reconstruction for engineering-drawing case 02.

The photographed exercise contains no dimensions.  The values below preserve
the visible proportions only and must not be treated as measured dimensions.

Axes: X = width in the front view, Y = depth (front is negative), Z = up.
"""

from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
LOCAL_PACKAGES = ROOT / "tmp" / "case02-python"
if LOCAL_PACKAGES.exists():
    sys.path.insert(0, str(LOCAL_PACKAGES))

import numpy as np
import trimesh
from shapely.geometry import Polygon


BASE_WIDTH = 120.0
BASE_DEPTH = 80.0
BASE_THICKNESS = 10.0
BASE_FRONT_RADIUS = 14.0

LUG_WIDTH = 80.0
LUG_DEPTH = 18.0
LUG_REAR_Y = 40.0
LUG_SPRING_Z = 55.0
LUG_TOP_RADIUS = 40.0
LUG_HOLE_RADIUS = 16.0

RIB_WIDTH = 16.0
RIB_FRONT_Y = -24.0
RIB_REAR_Y = LUG_REAR_Y - LUG_DEPTH
RIB_TOP_Z = 42.0

MOUNT_HOLE_X = 38.0
MOUNT_HOLE_Y = -20.0
MOUNT_HOLE_RADIUS = 8.0


def rounded_front_base_profile() -> Polygon:
    half_w = BASE_WIDTH / 2
    half_d = BASE_DEPTH / 2
    r = BASE_FRONT_RADIUS
    points: list[tuple[float, float]] = [(-half_w, half_d), (half_w, half_d), (half_w, -half_d + r)]
    right_center = (half_w - r, -half_d + r)
    for angle in np.linspace(0.0, -np.pi / 2, 17)[1:]:
        points.append((right_center[0] + r * np.cos(angle), right_center[1] + r * np.sin(angle)))
    points.append((-half_w + r, -half_d))
    left_center = (-half_w + r, -half_d + r)
    for angle in np.linspace(-np.pi / 2, -np.pi, 17)[1:]:
        points.append((left_center[0] + r * np.cos(angle), left_center[1] + r * np.sin(angle)))
    return Polygon(points)


def arch_profile() -> Polygon:
    half_w = LUG_WIDTH / 2
    points: list[tuple[float, float]] = [(-half_w, BASE_THICKNESS), (-half_w, LUG_SPRING_Z)]
    for angle in np.linspace(np.pi, 0.0, 65)[1:]:
        points.append((LUG_TOP_RADIUS * np.cos(angle), LUG_SPRING_Z + LUG_TOP_RADIUS * np.sin(angle)))
    points.append((half_w, BASE_THICKNESS))
    return Polygon(points)


def extrude_plan(profile: Polygon, height: float) -> trimesh.Trimesh:
    return trimesh.creation.extrude_polygon(profile, height=height, engine="earcut")


def build_model() -> trimesh.Trimesh:
    base = extrude_plan(rounded_front_base_profile(), BASE_THICKNESS)

    # Extrude the X-Z arch profile along -Y from the rear edge.
    lug = extrude_plan(arch_profile(), LUG_DEPTH)
    profile_to_world = np.array(
        [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, -1.0, LUG_REAR_Y],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ]
    )
    lug.apply_transform(profile_to_world)

    # Central triangular gusset.  Its front view is rectangular, its top view
    # is a narrow strip, and its left view exposes the sloping edge.
    rib_profile = Polygon(
        [
            (RIB_FRONT_Y, BASE_THICKNESS),
            (RIB_REAR_Y, BASE_THICKNESS),
            (RIB_REAR_Y, RIB_TOP_Z),
        ]
    )
    rib = extrude_plan(rib_profile, RIB_WIDTH)
    rib_to_world = np.array(
        [
            [0.0, 0.0, 1.0, -RIB_WIDTH / 2],
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ]
    )
    rib.apply_transform(rib_to_world)

    body = trimesh.boolean.union([base, lug, rib], engine="manifold")

    cutters: list[trimesh.Trimesh] = []
    for x in (-MOUNT_HOLE_X, MOUNT_HOLE_X):
        cutter = trimesh.creation.cylinder(radius=MOUNT_HOLE_RADIUS, height=BASE_THICKNESS + 4, sections=64)
        cutter.apply_translation([x, MOUNT_HOLE_Y, BASE_THICKNESS / 2])
        cutters.append(cutter)

    lug_hole = trimesh.creation.cylinder(radius=LUG_HOLE_RADIUS, height=LUG_DEPTH + 4, sections=96)
    rotate_z_to_y = trimesh.transformations.rotation_matrix(-np.pi / 2, [1.0, 0.0, 0.0])
    lug_hole.apply_transform(rotate_z_to_y)
    lug_hole.apply_translation([0.0, LUG_REAR_Y - LUG_DEPTH / 2, LUG_SPRING_Z])
    cutters.append(lug_hole)

    body = trimesh.boolean.difference([body, *cutters], engine="manifold")
    body.remove_unreferenced_vertices()
    body.visual.vertex_colors = np.tile([75, 116, 166, 255], (len(body.vertices), 1))
    return body


def validate(model: trimesh.Trimesh) -> dict[str, object]:
    expected = np.array(
        [
            [-BASE_WIDTH / 2, -BASE_DEPTH / 2, 0.0],
            [BASE_WIDTH / 2, BASE_DEPTH / 2, LUG_SPRING_Z + LUG_TOP_RADIUS],
        ]
    )
    if not np.allclose(model.bounds, expected, atol=0.15):
        raise AssertionError(f"unexpected bounds: {model.bounds.tolist()}")
    if not model.is_watertight:
        raise AssertionError("model is not watertight")
    if model.volume <= 0:
        raise AssertionError("model volume must be positive")
    return {
        "bounds_mm": np.round(model.bounds, 3).tolist(),
        "volume_mm3": round(float(model.volume), 3),
        "watertight": bool(model.is_watertight),
        "vertices": int(len(model.vertices)),
        "faces": int(len(model.faces)),
    }


def export_model(model: trimesh.Trimesh) -> dict[str, str]:
    output = ROOT / "deliverables" / "engineering-drawing-case-02" / "models"
    output.mkdir(parents=True, exist_ok=True)
    stl_path = output / "mounting-bracket.stl"
    glb_path = output / "mounting-bracket.glb"
    model.export(stl_path)
    # model-viewer uses Y-up while this CAD model uses Z-up.  Rotate the display
    # copy so CAD +Z becomes web +Y.  Keep the STL in native CAD coordinates.
    display_model = model.copy()
    display_model.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1.0, 0.0, 0.0]))
    scene = trimesh.Scene(display_model)
    scene.export(glb_path)
    return {"stl": str(stl_path), "glb": str(glb_path)}


if __name__ == "__main__":
    mesh = build_model()
    print(validate(mesh))
    print(export_model(mesh))
