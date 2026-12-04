"""Case 03: vertical regular-pentagonal prism with three surface points.

No downloaded CAD/engineering-drawing skill is used.  Geometry is reconstructed
directly from the photographed orthographic exercise.

Axes: X = front-view horizontal, Y = depth (front positive), Z = up.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
LOCAL_PACKAGES = ROOT / "tmp" / "case02-python"
if LOCAL_PACKAGES.exists():
    sys.path.insert(0, str(LOCAL_PACKAGES))

import numpy as np
import trimesh
from shapely.geometry import Polygon


RADIUS = 50.0
HEIGHT = 100.0

# Normalized source positions read from the photographed front view.
SOURCE_POINTS = {
    "A": {"x_norm": 0.70, "z_norm": 0.728, "face": "rear_right", "color": [214, 62, 50, 255]},
    "B": {"x_norm": 0.13, "z_norm": 0.459, "face": "front_left", "color": [25, 135, 84, 255]},
    "C": {"x_norm": 0.93, "z_norm": 0.280, "face": "front_right", "color": [242, 153, 32, 255]},
}


def pentagon_vertices() -> np.ndarray:
    """Point-up regular pentagon in plan; front is +Y."""
    angles = np.deg2rad([90, 18, -54, -126, 162])
    # Image-plan rear is up.  World front is +Y, so the top vertex is rear.
    return np.column_stack([RADIUS * np.cos(angles), -RADIUS * np.sin(angles)])


def face_y(face: str, x: float) -> float:
    """Return depth coordinate on the requested lateral face."""
    rear_slope = (1.0 - np.cos(np.deg2rad(72))) / np.sin(np.deg2rad(72))
    front_slope = (np.cos(np.deg2rad(36)) + np.cos(np.deg2rad(72))) / (
        np.sin(np.deg2rad(72)) - np.sin(np.deg2rad(36))
    )
    if face == "rear_right":
        return -RADIUS + rear_slope * x
    if face == "front_left":
        return -np.cos(np.deg2rad(72)) * RADIUS + front_slope * (x + np.sin(np.deg2rad(72)) * RADIUS)
    if face == "front_right":
        return -np.cos(np.deg2rad(72)) * RADIUS + front_slope * (np.sin(np.deg2rad(72)) * RADIUS - x)
    raise ValueError(face)


def point_coordinates() -> dict[str, np.ndarray]:
    half_width = np.sin(np.deg2rad(72)) * RADIUS
    points: dict[str, np.ndarray] = {}
    for name, spec in SOURCE_POINTS.items():
        x = (2.0 * spec["x_norm"] - 1.0) * half_width
        y = face_y(str(spec["face"]), x)
        z = float(spec["z_norm"]) * HEIGHT
        points[name] = np.array([x, y, z])
    return points


def build_prism() -> trimesh.Trimesh:
    vertices_2d = pentagon_vertices()
    polygon = Polygon(vertices_2d)
    mesh = trimesh.creation.extrude_polygon(polygon, height=HEIGHT, engine="earcut")
    mesh.visual.vertex_colors = np.tile([91, 128, 170, 255], (len(mesh.vertices), 1))
    return mesh


def web_transform() -> np.ndarray:
    # CAD +Z becomes web +Y for model-viewer.
    return trimesh.transformations.rotation_matrix(-np.pi / 2, [1.0, 0.0, 0.0])


def export() -> dict[str, object]:
    prism = build_prism()
    if not prism.is_watertight:
        raise AssertionError("pentagonal prism is not watertight")
    half_width = np.sin(np.deg2rad(72)) * RADIUS
    front_y = np.cos(np.deg2rad(36)) * RADIUS
    expected = np.array([[-half_width, -RADIUS, 0], [half_width, front_y, HEIGHT]])
    if not np.allclose(prism.bounds, expected, atol=0.01):
        raise AssertionError(prism.bounds)

    output = ROOT / "deliverables" / "engineering-drawing-case-03" / "models"
    output.mkdir(parents=True, exist_ok=True)
    stl_path = output / "pentagonal-prism.stl"
    glb_path = output / "pentagonal-prism-points.glb"
    prism.export(stl_path)

    scene = trimesh.Scene()
    display_prism = prism.copy()
    display_prism.apply_transform(web_transform())
    scene.add_geometry(display_prism, node_name="pentagonal-prism")

    points = point_coordinates()
    for name, coord in points.items():
        sphere = trimesh.creation.icosphere(subdivisions=3, radius=3.1)
        sphere.apply_translation(coord)
        sphere.visual.vertex_colors = np.tile(SOURCE_POINTS[name]["color"], (len(sphere.vertices), 1))
        sphere.apply_transform(web_transform())
        scene.add_geometry(sphere, node_name=f"point-{name}")

    scene.export(glb_path)

    metadata = {
        "bounds_mm": np.round(prism.bounds, 3).tolist(),
        "watertight": bool(prism.is_watertight),
        "volume_mm3": round(float(prism.volume), 3),
        "points_mm": {name: np.round(coord, 3).tolist() for name, coord in points.items()},
        "glb": str(glb_path),
        "stl": str(stl_path),
    }
    (output / "projection-data.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return metadata


if __name__ == "__main__":
    print(json.dumps(export(), ensure_ascii=False, indent=2))
