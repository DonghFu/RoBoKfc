"""Small modelling vocabulary for the RoBoKfc set. Units are metres, +Z is up."""

import os
from functools import lru_cache
from math import copysign, cos, pi, sin, tau
from pathlib import Path

import bpy  # Importing bpy registers bmesh and mathutils.

import bmesh
from mathutils import Vector, Matrix
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs/assets"
BUILD = ROOT / "build"
ZERO = (0, 0, 0)
FRONT = (pi / 2, 0, 0)
SIDE = (0, pi / 2, 0)


def init_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Kitchen skylight")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs[0].default_value = (0.6, 0.69, 0.84, 1)
    background.inputs[1].default_value = 0.29
    BUILD.mkdir(parents=True, exist_ok=True)
    return scene


def color(s):
    if not isinstance(s, str):
        return s

    def to_linear(v):
        c = v / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (*(to_linear(int(s[i : i + 2], 16)) for i in (0, 2, 4)), 1)


def material(name, base, rough=0.38, metal=0, *, coat=0, glow=0, noise=None, sheen=0):
    """Optional noise tuple = (frequency per metre, bump strength, relief, second colour)."""
    m = bpy.data.materials.new(name)
    m.diffuse_color = color(base)
    m.use_nodes = True
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    bs = nodes["Principled BSDF"]
    inputs = bs.inputs
    inputs["Base Color"].default_value = color(base)
    inputs["Metallic"].default_value = metal
    inputs["Roughness"].default_value = rough
    inputs["Coat Weight"].default_value = coat
    inputs["Coat Roughness"].default_value = rough * 0.65
    inputs["Sheen Weight"].default_value = sheen
    if glow:
        inputs["Emission Color"].default_value = color(base)
        inputs["Emission Strength"].default_value = glow
    if noise:
        scale, strength, distance, other = noise
        coord = nodes.new("ShaderNodeTexCoord")
        tex = nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 3.0
        tex.inputs["Roughness"].default_value = 0.7
        link(coord.outputs["Object"], tex.inputs["Vector"])
        if other:
            ramp = nodes.new("ShaderNodeValToRGB")
            a, b = ramp.color_ramp.elements
            a.position, b.position = 0.28, 0.73
            a.color, b.color = color(base), color(other)
            link(tex.outputs["Fac"], ramp.inputs[0])
            link(ramp.outputs[0], inputs["Base Color"])
        if strength:
            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = strength
            bump.inputs["Distance"].default_value = distance
            link(tex.outputs["Fac"], bump.inputs["Height"])
            link(bump.outputs["Normal"], inputs["Normal"])
    return m


def node(name, data=None, loc=ZERO, parent=None, rot=ZERO):
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent, ob.location, ob.rotation_euler = parent, loc, rot
    return ob


def group(name, loc=ZERO, parent=None, rot=ZERO):
    return node(name, None, loc, parent, rot)


def mesh(name, verts, faces, mat, loc=ZERO, parent=None, rot=ZERO, smooth=True):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.materials.append(mat)
    data.update()
    if smooth:
        data.polygons.foreach_set("use_smooth", [True] * len(data.polygons))
    return node(name, data, loc, parent, rot)


@lru_cache(None)
def _solid(kind, dims, mat, bevel, seg):
    bm = bmesh.new()
    if kind == "box":
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*dims, 1)))
    elif kind == "ball":
        bmesh.ops.create_uvsphere(
            bm, u_segments=seg, v_segments=seg // 2, radius=1, matrix=Matrix.Diagonal((*dims, 1))
        )
    else:
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=seg,
            radius1=dims[0],
            radius2=dims[1],
            depth=dims[2],
        )
    if bevel:
        if kind == "box":
            edges = list(bm.edges)
        else:
            edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(
            bm,
            geom=edges,
            offset=bevel,
            segments=4 if bevel > 0.002 else 2,
            affect="EDGES",
            clamp_overlap=True,
        )
    for f in bm.faces:
        f.smooth = kind == "ball" or (len(f.verts) == 4 and (kind != "box" or bevel > 0))
    data = bpy.data.meshes.new(kind)
    bm.to_mesh(data)
    bm.free()
    data.materials.append(mat)
    return data


def _piece(name, kind, loc, dims, mat, bevel, parent, rot, seg):
    data = _solid(kind, tuple(dims), mat, bevel, seg)
    obj = node(name, data, loc, parent, rot)
    if bevel or kind == "tube":
        weighted = obj.modifiers.new("Machined edges", "WEIGHTED_NORMAL")
        weighted.keep_sharp = True
        weighted.weight = 75
    return obj


def box(name, loc, size, mat, bevel=0, parent=None, rot=ZERO):
    return _piece(name, "box", loc, size, mat, bevel, parent, rot, 0)


def cylinder(name, loc, r, length, mat, bevel=0, parent=None, rot=ZERO, *, top=None, seg=40):
    return _piece(
        name, "tube", loc, (r, r if top is None else top, length), mat, bevel, parent, rot, seg
    )


def ball(name, loc, radii, mat, parent=None, rot=ZERO, seg=32):
    if isinstance(radii, (float, int)):
        radii = (radii,) * 3
    return _piece(name, "ball", loc, radii, mat, 0, parent, rot, seg)


def wire(name, points, r, mat, parent=None, loop=False, *, quality=2):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, quality
    c.use_fill_caps = True
    p = c.splines.new("POLY")
    pts = list(points)
    p.points.add(len(pts) - 1)
    p.points.foreach_set("co", [v for xyz in pts for v in (*xyz, 1)])
    p.use_cyclic_u = loop
    c.materials.append(mat)
    return node(name, c, ZERO, parent)


def ring(name, loc, radius, wire_r, mat, parent=None, rot=ZERO, seg=48):
    o = wire(
        name,
        [(radius * cos(i * tau / seg), radius * sin(i * tau / seg), 0) for i in range(seg)],
        wire_r,
        mat,
        parent,
        True,
    )
    o.location, o.rotation_euler = loc, rot
    return o


def grid(
    name,
    u,
    v,
    fn,
    mat,
    loc=ZERO,
    parent=None,
    rot=ZERO,
    *,
    loop=False,
    caps=False,
    thickness=0,
    flip=False,
    smooth=True,
):
    """Sweep u samples around (or along) each of v+1 rings."""
    stride = u if loop else u + 1
    vs = [fn(i / u, j / v) for j in range(v + 1) for i in range(stride)]
    fs = []
    for j in range(v):
        for i in range(u):
            a = j * stride + i
            b = j * stride + (i + 1) % stride
            fs.append((a, b, b + stride, a + stride))
    if caps:
        fs.extend([tuple(reversed(range(stride))), tuple(range(v * stride, (v + 1) * stride))])
    if flip:
        fs = [f[::-1] for f in fs]
    ob = mesh(name, vs, fs, mat, loc, parent, rot, smooth)
    if thickness:
        sol = ob.modifiers.new("Wall", "SOLIDIFY")
        sol.thickness, sol.offset = thickness, 0
    return ob


def power(x, n):
    return copysign(abs(x) ** n, x)


def profile(name, loc, rows, mat, parent=None, *, n=1, seg=60, warp=None, caps=True, rot=ZERO):
    """Closed round or super-elliptical cross sections. Each row is (z, rx, ry[, dy])."""

    def fn(u, v):
        row = rows[round(v * (len(rows) - 1))]
        z, rx, ry = row[:3]
        a = tau * u
        x, y = rx * power(cos(a), n), ry * power(sin(a), n)
        if len(row) > 3:
            y += row[3]
        if warp:
            return warp(x, y, z, a, v)
        return x, y, z

    return grid(name, seg, len(rows) - 1, fn, mat, loc, parent, rot, loop=True, caps=caps)


@lru_cache(None)
def font_file(font):
    dest = BUILD / (font + ".ttf")
    f = TTFont(ASSETS / "font" / (font + ".woff2"))
    if "fvar" in f:
        f = instantiateVariableFont(f, {"wght": 800})
    f.flavor = None
    temp = dest.with_suffix(f".{os.getpid()}.tmp")
    f.save(temp)
    temp.replace(dest)
    return dest


@lru_cache(None)
def _font(name):
    return bpy.data.fonts.load(str(font_file(name)))


def lettering(msg, loc, size, mat, parent=None, rot=FRONT, *, font="manrope", depth=0.00025):
    data = bpy.data.curves.new(msg, "FONT")
    data.body, data.align_x, data.align_y = msg, "CENTER", "CENTER"
    data.font, data.size = _font(font), size
    data.resolution_u, data.extrude = 5, depth
    data.materials.append(mat)
    return node(msg, data, loc, parent, rot)


def orient(ob, origin, end, axis="Z", up="Y"):
    ob.location = origin
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (Vector(end) - Vector(origin)).to_track_quat(axis, up)


def lamp(name, loc, target, energy, size, tint=(1, 1, 1), height=None):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.shape, data.size, data.color = energy, "RECTANGLE", size, tint
    data.size_y = size if height is None else height
    ob = node(name, data)
    orient(ob, loc, target, "-Z")
    return ob
