"""Sample visible set pieces for the point-cloud viewer. No capture or depth data needed."""

import bpy
import numpy as np

from geometry import ASSETS, init_scene, node
from materials import Palette
from story import Shift

DEST = ASSETS / "models"


def descendants(roots):
    objects = set(roots)
    for root in roots:
        objects.update(root.children_recursive)
    return objects


def rgb(mat):
    """High-contrast colours for a dark background, preserving the set's palette."""
    if not mat:
        return (0.67, 0.75, 0.82)
    name = mat.name
    if name.startswith(
        ("Anodised", "Graphite", "Machined", "Polished", "Black anodised", "Brushed")
    ):
        return (0.51, 0.69, 0.87)
    if name.startswith(("Brioche", "Fries", "Crumb coating", "Fryer")):
        return (1.0, 0.59, 0.16)
    if name.startswith(("Twill", "Card stock", "Signal")):
        return (1.0, 0.13, 0.13)
    if name.startswith("Leaf"):
        return (0.61, 0.92, 0.27)
    if name.startswith("Canvas"):
        return (0.22, 0.30, 0.42)
    if name.startswith(("Sensor illumination", "Optical")):
        return (0.14, 0.91, 1)
    return np.maximum(0.096, np.power(np.array(mat.diffuse_color[:3]), 1 / 2.2))


def canonical(triangles):
    """Sort faces and rotate their starting corners without changing winding.

    Parallel mesh tessellation can emit equal triangles in a different order.
    Quantising to micrometres keeps float jitter from reordering them.
    """
    tris = np.rint(triangles * 1e6).astype(np.int32)
    # Select the smallest XYZ corner, preserving the cyclic order of the face.
    first = np.lexsort((tris[:, :, 2], tris[:, :, 1], tris[:, :, 0]), axis=1)[:, 0]
    ordered = tris[np.arange(len(tris))[:, None], (first[:, None] + np.arange(3)) % 3]
    keys = ordered.reshape(len(ordered), 9)
    return ordered[np.lexsort(keys.T[::-1])].astype(float) * 1e-6


def write_cloud(name, objects, count, *, clip=False):
    """Store xyz as signed normalised shorts, then rgb + surfel intensity as bytes."""
    bpy.context.view_layer.update()
    dep = bpy.context.evaluated_depsgraph_get()
    triangles = []
    colors = []
    for obj in sorted(objects, key=lambda x: x.name):
        if obj.type not in ("MESH", "CURVE", "FONT"):
            continue
        ev = obj.evaluated_get(dep)
        data = ev.to_mesh()
        if len(data.vertices) == 0 or not data.polygons:
            ev.to_mesh_clear()
            continue
        data.calc_loop_triangles()
        verts = np.empty((len(data.vertices), 3), np.float32)
        data.vertices.foreach_get("co", verts.ravel())
        indices = np.empty((len(data.loop_triangles), 3), np.int32)
        data.loop_triangles.foreach_get("vertices", indices.ravel())
        world = np.array(ev.matrix_world)
        transformed = verts @ world[:3, :3].T + world[:3, 3]
        triangles.append(canonical(transformed[indices]))
        colors.append(np.tile(rgb(obj.active_material), (len(indices), 1)))
        ev.to_mesh_clear()
    faces = np.concatenate(triangles)
    colors = np.concatenate(colors)
    a = faces[:, 1] - faces[:, 0]
    b = faces[:, 2] - faces[:, 0]
    normals = np.cross(a, b)
    area = np.linalg.norm(normals, axis=1)
    normals /= np.maximum(1e-20, area[:, None])
    rng = np.random.default_rng(124)
    # Reserve some points for thin details like seams, sensors and wire mesh.
    weights = area**0.84
    selected = rng.choice(len(faces), size=count, p=weights / weights.sum())
    u, v = rng.random((2, count, 1))
    flip = (u + v) > 1
    u[flip] = 1 - u[flip]
    v[flip] = 1 - v[flip]
    position = faces[selected, 0] + u * a[selected] + v * b[selected]
    albedo = colors[selected]
    n = normals[selected]
    brightness = 0.43 + 0.56 * np.maximum(n @ [-0.33, -0.63, 0.699], 0)
    brightness += 0.12 * np.maximum(n @ [0.6, 0.65, 0.4], 0)
    if clip:
        keep = position[:, 2] > -0.01
        position, albedo, brightness = position[keep], albedo[keep], brightness[keep]
    # Fit using geometry bounds, not the extrema of the random sample.
    lo = faces.min(axis=(0, 1))
    hi = faces.max(axis=(0, 1))
    if clip:
        lo[2] = -0.01
    position -= (hi + lo) / 2
    position /= max(hi - lo) / 2
    position = position[:, [0, 2, 1]] * [1, 1, -1]
    values = np.empty((len(position), 10), dtype=np.uint8)
    values[:, :6] = np.ascontiguousarray(np.round(position * 32765), dtype="<i2").view(np.uint8)
    values[:, 6:9] = np.uint8(np.clip(albedo * 255, 0, 255))
    values[:, 9] = np.uint8(np.clip(brightness * 254, 0, 255))
    path = DEST / (name + ".bin")
    path.write_bytes(values.tobytes())
    print(path.name, len(position), "points")


def main():
    init_scene()
    DEST.mkdir(exist_ok=True, parents=True)
    p = Palette()
    s = Shift(p, node("Camera", bpy.data.cameras.new("Camera")))
    s.frame(1.1)
    robot = s.robot
    write_cloud("cook", descendants([robot.body]), 104000, clip=True)
    hand = robot.arms[-1][2]
    write_cloud("fryer", descendants([s.fryer.basket, hand]), 57500)
    s.frame(16.95)
    # Offset the two upper layers so visitors can inspect the sandwich from any side.
    s.fillet.location.z += 0.014
    s.crown.location.z += 0.038
    stage = s.stations["Build"]
    base = next(o for o in stage.children if o.name.startswith("Prepared heel"))
    write_cloud("burger", descendants([base, s.crown, s.fillet]), 62000)
    s.frame(21.38)
    write_cloud("tray", descendants([s.tray]), 81000)


if __name__ == "__main__":
    main()
