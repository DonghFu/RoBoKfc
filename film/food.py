"""Procedural food meshes. The sandwich has three independently manipulable parts."""

from math import cos, pi, sin, sqrt, tau
from random import Random

from mathutils import Quaternion, Vector

from geometry import ball, box, cylinder, grid, group, lettering, mesh, profile, wire

FILLET_Z = 0.045
CROWN_Z = 0.076


def heel(p, loc, parent):
    base = group("Prepared heel", loc, parent)
    profile(
        "Toasted bun",
        (0, 0, 0),
        [
            (0, 0.049, 0.049),
            (0.002, 0.059, 0.059),
            (0.007, 0.063, 0.064),
            (0.017, 0.065, 0.065),
            (0.024, 0.065, 0.065),
            (0.026, 0.062, 0.062),
        ],
        p.toast,
        base,
    )
    cylinder("Crumb", (0, 0, 0.025), 0.064, 0.005, p.crumb, 0.002, base)
    cylinder("Mayo", (0, 0, 0.028), 0.061, 0.005, p.sauce, 0.002, base)
    rng = Random(904)
    for i in range(9):
        a = i * tau / 9
        r = rng.uniform(0.032, 0.042)

        def leaf(u, v, i=i):
            t = tau * u
            width = (0.046 + 0.005 * sin(11 * t + i) + 0.003 * sin(27 * t)) * v
            return (
                width * 0.8 * cos(t),
                width * sin(t),
                (
                    0.001 * sin(7 * t)
                    + v * v * (0.0061 * sin(6 * t + i) + 0.003 * cos(19 * t) - 0.005)
                    + 0.004 * v * sin(3 * t + i)
                ),
            )

        grid(
            "Ruffled lettuce",
            96,
            8,
            leaf,
            p.lettuce[i % 3],
            (r * cos(a), r * sin(a), 0.032 + i * 0.00029),
            base,
            (0.11 * sin(i), 0.07 * cos(i), a + 0.65),
            loop=True,
            thickness=0.0011,
            flip=True,
        )
    for i in range(3):
        a = i * tau / 3
        cylinder(
            "Tomato slice",
            (0.023 * cos(a), 0.018 * sin(a), 0.04 + i * 0.0007),
            0.043,
            0.007,
            p.tomato,
            0.002,
            base,
            (0.03 * i, 0, a),
        )
    return base


def fillet(p, loc, parent):
    meat = group("Crispy chicken", loc, parent)
    rng = Random(61)

    def shape(a):
        return 1 + 0.039 * sin(7 * a) + 0.023 * cos(13 * a) + 0.019 * sin(19 * a + 0.51)

    def batter(u, v):
        a = tau * u
        t = (v - 0.5) * pi
        r = shape(a) * (0.063 + rng.uniform(-0.002, 0.002)) * cos(t) ** 0.53
        z = 0.0145 + 0.014 * sin(t) + 0.0017 * sin(6 * a) * cos(t) + rng.uniform(-0.001, 0.001)
        return r * cos(a), r * sin(a) * 1.06, z

    grid("Craggy fillet", 143, 45, batter, p.crust[1], parent=meat, loop=True, caps=True)
    # Separate jagged flakes catch the light along the silhouette.
    chunks = [([], []) for _ in p.crust]
    for i in range(1900):
        a = rng.random() * tau
        t = rng.uniform(-0.76, 1.49)
        radius = 0.063 * shape(a) * cos(t) ** 0.53
        x, y = radius * cos(a), radius * sin(a) * 1.06
        z = 0.014 + 0.014 * sin(t) + 0.0017 * sin(6 * a) * cos(t)
        if i % 4 == 0:
            radius = 0.062 * sqrt(rng.random())
            x, y, z = radius * cos(a), radius * sin(a), 0.028
        verts, faces = chunks[rng.choices([0, 1, 2], [0.23, 0.5, 0.27])[0]]
        start = len(verts)
        size = rng.uniform(0.0013, 0.0049)
        for j in range(5):
            phi = tau * j / 5 + a
            rad = size * rng.uniform(0.5, 1.45)
            verts.append(
                (x + rad * cos(phi), y + rad * sin(phi), z + size * rng.uniform(-0.7, 0.7))
            )
        verts.extend(
            [(x, y, z - size * 0.72), (x + size * 0.5, y, z + size * rng.uniform(0.5, 1.4))]
        )
        for j in range(5):
            i0, i1 = start + j, start + (j + 1) % 5
            faces.extend([(i0, i1, start + 6), (i1, i0, start + 5)])
    for ma, (vs, fs) in zip(p.crust, chunks, strict=True):
        mesh("Breading", vs, fs, ma, parent=meat, smooth=False)
    return meat


def crown(p, loc, parent):
    bun = group("Sesame crown", loc, parent)

    # Low skirt, then a broad dome with hand-shaped irregularities.
    def skin(a, t):
        ca, sa = cos(a), sin(a)
        r = 0.066 * cos(t) * (1 + 0.009 * sin(5 * a) + 0.006 * sin(9 * a))
        return (
            0.998 * r * ca,
            1.005 * r * sa,
            0.008 + 0.038 * sin(t) + 0.0013 * sin(4 * a) * cos(t),
        )

    def fn(u, v):
        return skin(tau * u, v * pi * 0.499)

    grid("Brioche dome", 108, 28, fn, p.toast, parent=bun, loop=True, caps=True)
    profile(
        "Split edge",
        (0, 0, 0),
        [(0, 0.06, 0.061), (0.002, 0.065, 0.065), (0.009, 0.066, 0.066), (0.01, 0.064, 0.065)],
        p.crumb,
        bun,
    )
    for j in range(2):
        wire(
            "Mayo ribbon",
            [
                (
                    0.054 * cos(i * 0.08),
                    0.054 * sin(i * 0.08),
                    0.001 + j * 0.002 + 0.0022 * sin(0.7 * i),
                )
                for i in range(79)
            ],
            0.004,
            p.sauce,
            bun,
        )
    rng = Random(227)
    for i in range(124):
        a = i * 2.3999632 + rng.uniform(-0.12, 0.12)
        t = 0.35 + 1.15 * (1 - sqrt((i + 0.5) / 124))
        x, y, z = skin(a, t)
        normal = Vector(
            (0.038 * cos(t) * cos(a), 0.038 * cos(t) * sin(a), 0.066 * sin(t))
        ).normalized()
        seed = ball("Sesame", (x, y, z + 0.0004), (0.0019, 0.00091, 0.00061), p.seed, bun, seg=10)
        q = normal.to_track_quat("Z", "Y")
        seed.rotation_mode = "QUATERNION"
        seed.rotation_quaternion = q @ Quaternion((0, 0, 1), rng.random() * tau)
    return bun


def fries_box(p, loc, parent, angle=0.1):
    sleeve = group("Fries", loc, parent, (0, 0, angle))
    rng = Random(53)
    for s in (-1, 1):

        def panel(u, v, s=s):
            x = 2 * u - 1
            h = (0.081 + 0.026 * x * x) if s == -1 else (0.119 - 0.012 * x * x)
            return x * (0.042 + 0.014 * v), s * (0.022 + 0.011 * v) * (1 - 0.37 * x * x), v * h

        grid("Sleeve face", 36, 5, panel, p.pack, parent=sleeve, thickness=0.0011, flip=s > 0)
        wire("Edge", [panel(i / 32, 1) for i in range(33)], 0.0009, p.paper, sleeve)

        def side(u, v, s=s):
            return s * (0.042 + 0.014 * v), (2 * u - 1) * (0.022 + 0.011 * v) * 0.63, v * 0.107

        grid("Carton side", 3, 6, side, p.pack, parent=sleeve, thickness=0.0011, flip=s < 0)
    for s in (-1, 1):

        def stripe(u, v, s=s):
            x = s * (0.6 + 0.23 * u)
            h = 0.081 + 0.026 * x * x
            return x * (0.042 + 0.014 * v), -(0.023 + 0.011 * v) * (1 - 0.37 * x * x), v * h

        grid("Sleeve stripe", 6, 6, stripe, p.paper, parent=sleeve)
    lettering("KFC", (0, -0.032, 0.042), 0.031, p.paper, sleeve, (1.445, 0, 0), font="bitter")
    for row in range(4):
        for i in range(9):
            x, y = (i - 4) * 0.0095, (row - 1.5) * 0.008
            height = rng.uniform(0.086, 0.121)
            box(
                "French fry",
                (x, y, 0.091 + rng.uniform(-0.005, 0.01)),
                (0.009, 0.009, height),
                rng.choice(p.fries),
                0.0014,
                sleeve,
                (
                    rng.uniform(-0.083, 0.083) - y * 5.7,
                    rng.uniform(-0.10, 0.10) + x * 4.8,
                    rng.uniform(-0.6, 0.6),
                ),
            )
    return sleeve


def wrapper(p, loc, parent):
    o = group("Greaseproof paper", loc, parent, (0, 0, -0.07))

    def sheet(u, v):
        x, y = 2 * u - 1, 2 * v - 1
        z = (0.0017 + 0.0008 * sin(u * 36) + 0.0009 * sin(v * 19) + 0.002 * sin(v * 8 + u * 17)) * (
            x**8 + y**8
        )
        return x * 0.111, y * 0.093, z

    grid("Wrap", 48, 40, sheet, p.paper, parent=o, thickness=0.0003)
    for sign in (-1, 1):
        for i in range(2):

            def stripe(u, v, i=i, sign=sign):
                x, y, z = sheet(0.5 + sign * (0.39 + 0.036 * i + 0.016 * u), v)
                return x, y, z + 0.0003

            grid("Paper stripe", 4, 40, stripe, p.pack, parent=o)
    return o
