"""Kinematic model of the short-order cook, with a two-link solve per arm."""

from math import cos, pi, sin, sqrt, tau

from mathutils import Vector

from geometry import (
    FRONT,
    SIDE,
    ball,
    box,
    cylinder,
    grid,
    group,
    lettering,
    mesh,
    orient,
    profile,
    ring,
    wire,
)

BODY_Y = 0.342
SHOULDER_X = 0.219
SHOULDER_Z = 0.477
UPPER, FORE = 0.315, 0.311
WRIST = 0.137


def cap(p, head):
    hat = group("Crew cap", (0, 0.003, 0.056), head, (-0.058, 0.012, -0.022))
    rows = [
        (0, 0.121, 0.108),
        (0.005, 0.122, 0.11),
        (0.026, 0.12, 0.11),
        (0.054, 0.116, 0.107),
        (0.076, 0.105, 0.098),
        (0.092, 0.084, 0.079),
        (0.104, 0.057, 0.053),
        (0.11, 0.026, 0.025),
        (0.112, 0.004, 0.004),
    ]
    profile("Red uniform cap", (0, 0, 0), rows, p.cloth, hat, n=0.82)
    for i in range(6):
        a = i * tau / 6
        x, y = cos(a), sin(a)
        wire(
            "Panel seam",
            [
                (
                    (rx + 0.0004) * x * abs(x or 1) ** (-0.18),
                    (ry + 0.0004) * y * abs(y or 1) ** (-0.18),
                    z,
                )
                for z, rx, ry in rows
            ],
            0.00074,
            p.trim,
            hat,
        )
    ball("Crown button", (0, 0, 0.112), (0.012, 0.012, 0.005), p.cloth, hat)

    def bill(u, v):
        t = u * 2 - 1
        front = sqrt(max(0, 1 - t * t))
        return (
            0.115 * t,
            -0.044 - (0.032 + 0.118 * v) * front**0.72,
            0.006 - 0.020 * t * t - 0.017 * v * front,
        )

    grid("Curved bill", 48, 10, bill, p.cloth, parent=hat, thickness=0.004, flip=True)
    for v in (0.982, 0.926, 0.87):
        wire("Brim binding", [bill(i / 70, v) for i in range(71)], 0.00065, p.trim, hat)
    # Keep the embroidery readable along the front panel of the cap.
    lettering(
        "KFC", (0, -0.1105, 0.045), 0.061, p.paper, hat, (1.457, 0, 0), font="bitter", depth=0.001
    )
    for s in (-1, 1):
        for i in range(3):
            box(
                "Hat stripe",
                (s * 0.118, 0.018 * (i - 1), 0.039),
                (0.002, 0.011, 0.031),
                p.paper,
                0.0007,
                hat,
                (0.14, 0.13 * s, 0.08 * s * (i - 1)),
            )


def sensor_head(p, body):
    head = group("Pan / tilt", (0, -0.016, 0.704), body)
    profile(
        "Head casing",
        (0, 0, 0),
        [
            (-0.118, 0.028, 0.036, 0.009),
            (-0.111, 0.065, 0.065, 0.006),
            (-0.092, 0.091, 0.084),
            (-0.062, 0.105, 0.095),
            (-0.025, 0.111, 0.098),
            (0.028, 0.112, 0.099),
            (0.062, 0.108, 0.096),
            (0.091, 0.086, 0.076),
            (0.108, 0.034, 0.038),
        ],
        p.shell,
        head,
        n=0.63,
    )
    for rad, w, front, ma in [(0.054, 0.109, -0.111, p.ink), (0.049, 0.106, -0.114, p.lens)]:
        rows = []
        for j in range(25):
            t = (j - 12) / 12
            x = w * max(0.13, (1 - 0.997 * abs(t) ** 3.5) ** 0.30)
            rows.append((0.001 + rad * t, x, 0.051 * (1 - 0.20 * t**4)))
        profile("Stereo camera window", (0, front + 0.051, 0), rows, ma, head, n=0.63, seg=72)
    for s in (-1, 1):
        for r, y, ma in [
            (0.0225, -0.112, p.ink),
            (0.019, -0.113, p.blue),
            (0.0137, -0.114, p.lens),
            (0.009, -0.115, p.blue),
            (0.005, -0.116, p.lens),
        ]:
            cylinder("Camera module", (s * 0.046, y, 0.001), r, 0.004, ma, 0.0007, head, FRONT)
        ring("Blue tracking rim", (s * 0.046, -0.115, 0.001), 0.0158, 0.00145, p.ice, head, FRONT)
        ring("Lens seal", (s * 0.046, -0.115, 0.001), 0.0209, 0.00063, p.dark, head, FRONT)
        ball("Glass reflection", (s * 0.046 - 0.004, -0.118, 0.005), 0.0018, p.bulb, head, seg=12)
        for i in range(4):
            box(
                "Heat sink",
                (s * (0.058 + 0.005 * i), -0.091, -0.070 + i * 0.0012),
                (0.002, 0.004, 0.011),
                p.ink,
                0.00085,
                head,
                (0.32, 0.25 * s, 0),
            )
        for x, r, d, ma in [
            (0.106, 0.056, 0.014, p.ink),
            (0.115, 0.05, 0.012, p.shell),
            (0.121, 0.041, 0.004, p.dark),
            (0.124, 0.036, 0.005, p.shell),
            (0.127, 0.019, 0.002, p.steel),
        ]:
            cylinder("Auditory module", (s * x, 0.008, -0.009), r, d, ma, 0.0015, head, SIDE)
        for i in range(6):
            a = tau * i / 6
            cylinder(
                "Captive bolt",
                (s * 0.127, 0.008 + 0.029 * sin(a), -0.009 + 0.029 * cos(a)),
                0.002,
                0.003,
                p.ink,
                0,
                head,
                SIDE,
                seg=6,
            )
    box("RGB-D bridge", (0, -0.114, 0.001), (0.025, 0.002, 0.01), p.ink, 0.001, head)
    for x in (-0.007, 0, 0.007):
        cylinder("Rangefinder", (x, -0.116, 0.001), 0.0026, 0.0017, p.blue, 0, head, FRONT, seg=16)
    box("Status LED", (0, -0.096, -0.063), (0.03, 0.004, 0.0035), p.ice, 0.001, head, (0.4, 0, 0))
    cap(p, head)
    return head


def uniform(p, body):
    # A tailored, slightly rumpled polo over the chest shell.
    def folds(x, y, z, a, v):
        m = (
            0.0027 * sin(9 * a + 17 * v)
            + 0.0017 * cos(14 * a - 9 * v)
            + 0.0012 * sin(24 * a + 5 * v)
        )
        return x + m * cos(a), y + m * sin(a), z

    rows = [
        (-0.22, 0.16, 0.11),
        (-0.09, 0.166, 0.113),
        (0.03, 0.158, 0.11),
        (0.12, 0.154, 0.111),
        (0.17, 0.165, 0.12),
        (0.19, 0.16, 0.121),
        (0.23, 0.172, 0.13),
        (0.28, 0.176, 0.127),
        (0.34, 0.184, 0.13),
        (0.394, 0.193, 0.13),
        (0.44, 0.198, 0.122),
        (0.48, 0.193, 0.113),
        (0.505, 0.186, 0.102),
        (0.525, 0.152, 0.088),
        (0.536, 0.105, 0.079),
        (0.539, 0.07, 0.068),
    ]
    profile("Crew polo", (0, 0, 0), rows, p.cloth, body, n=0.69, seg=96, warp=folds)
    for z, r, d, ma in [
        (0.546, 0.071, 0.035, p.ink),
        (0.561, 0.065, 0.017, p.steel),
        (0.583, 0.055, 0.045, p.ink),
        (0.594, 0.056, 0.014, p.dark),
    ]:
        cylinder("Neck servo", (0, -0.005, z), r, d, ma, 0.004, body)
    for i in range(5):
        ring("Neck bellows", (0, -0.005, 0.562 + 0.008 * i), 0.057, 0.003, p.rubber, body)
    for s in (-1, 1):
        flaps = [
            (0, -0.144, 0.44),
            (0.067 * s, -0.151, 0.413),
            (0.105 * s, -0.112, 0.516),
            (0.072 * s, -0.074, 0.546),
            (0.043 * s, -0.125, 0.518),
        ]
        flap = mesh("Polo collar", flaps, [(0, 1, 4), (1, 2, 3, 4)], p.trim, parent=body)
        flap.modifiers.new("Folded cloth", "SOLIDIFY").thickness = 0.004
        wire("White piping", flaps[:3], 0.0021, p.paper, body)
    for i in range(3):
        cylinder("Press stud", (0, -0.134, 0.424 + 0.02 * i), 0.004, 0.003, p.paper, 0, body, FRONT)

    def bib(u, v):
        x = (u * 2 - 1) * (0.118 + 0.063 * (1 - v) ** 0.6)
        y = -0.145 + 0.027 * (abs(x) / 0.17) ** 3 + 0.003 * cos(11 * u + v * 12) * (1 - v)
        return x, y, -0.19 + 0.578 * v - 0.006 * sin(u * pi)

    grid("Heavy apron", 48, 25, bib, p.apron, parent=body, thickness=0.003)
    for u in (0.014, 0.986):
        wire("Hem", [bib(u, i / 32) for i in range(33)], 0.0009, p.stitch, body)
    wire("Chest seam", [bib(i / 48, 0.986) for i in range(49)], 0.0009, p.stitch, body)
    for s in (-1, 1):
        path = [
            (0.098 * s, -0.147, 0.366),
            (0.099 * s, -0.152, 0.42),
            (0.107 * s, -0.139, 0.478),
            (0.114 * s, -0.11, 0.519),
            (0.113 * s, -0.042, 0.54),
            (0.111 * s, 0.012, 0.544),
            (0.113 * s, 0.094, 0.516),
            (0.105 * s, 0.12, 0.38),
        ]

        def strap(u, v, path=path):
            x, y, z = path[round(v * (len(path) - 1))]
            return x + 0.028 * (u - 0.5), y, z

        grid("Bib strap", 4, len(path) - 1, strap, p.apron, parent=body, thickness=0.004)
        box(
            "Buckle",
            (0.101 * s, -0.154, 0.405),
            (0.036, 0.009, 0.023),
            p.ink,
            0.003,
            body,
            (0.25, 0, 0),
        )
        box(
            "Webbing",
            (0.101 * s, -0.16, 0.405),
            (0.026, 0.004, 0.012),
            p.apron,
            0.001,
            body,
            (0.25, 0, 0),
        )
        cylinder("Rivet", (0.099 * s, -0.15, 0.365), 0.0045, 0.004, p.chrome, 0.001, body, FRONT)
    lettering("KFC", (0, -0.148, 0.305), 0.098, p.paper, body, font="bitter", depth=0.0007)
    for i in (-1, 0, 1):
        box("Apron stripe", (i * 0.013, -0.148, 0.242), (0.007, 0.001, 0.021), p.pack, 0, body)
    box("Pocket", (0, -0.146, 0.112), (0.237, 0.009, 0.113), p.apron, 0.004, body)
    wire("Stitching", [(-0.11, -0.151, 0.162), (0.11, -0.151, 0.162)], 0.00085, p.stitch, body)
    badge = group("Crew ID", (-0.15, -0.124, 0.433), body, (0, 0.028, -0.31))
    box("Name tag", (0, 0, 0), (0.071, 0.008, 0.029), p.paper, 0.003, badge)
    box("Name tag stripe", (-0.029, -0.004, 0), (0.01, 0.002, 0.026), p.red, 0.0009, badge)
    lettering("RoBoKfc", (0.005, -0.005, 0), 0.013, p.ink, badge)


def rotary(p, parent, z, radius):
    ball("Harmonic drive", (0, 0, z), radius, p.ink, parent)
    for s in (-1, 1):
        for d, r, m in [
            (0.74, 0.75, p.dark),
            (0.86, 0.65, p.steel),
            (0.92, 0.58, p.shell),
            (0.985, 0.43, p.ink),
        ]:
            cylinder("Bearing", (s * d * radius, 0, z), r * radius, 0.005, m, 0.001, parent, SIDE)
        for i in range(5):
            a = tau * i / 5
            cylinder(
                "Torx",
                (s * radius, 0.32 * radius * cos(a), z + 0.32 * radius * sin(a)),
                0.0023,
                0.002,
                p.steel,
                0,
                parent,
                SIDE,
                seg=6,
            )


def arm(p, side, body):
    upper = group("Shoulder", (side * SHOULDER_X, 0, SHOULDER_Z), body)
    fore = group("Elbow", parent=body)
    hand = group("Parallel gripper", parent=body)
    profile(
        "Sleeve",
        (0, 0, 0),
        [
            (-0.074, 0.005, 0.005),
            (-0.067, 0.039, 0.038),
            (-0.056, 0.056, 0.056),
            (-0.028, 0.079, 0.08),
            (0.02, 0.089, 0.09),
            (0.09, 0.079, 0.083),
            (0.117, 0.075, 0.08),
            (0.124, 0.076, 0.078),
            (0.145, 0.073, 0.073),
        ],
        p.cloth,
        upper,
        warp=lambda x, y, z, a, v: (
            x * (1 + 0.03 * sin(12 * a + v * 3)),
            y * (1 + 0.02 * sin(8 * a + v * 7)),
            z,
        ),
    )
    cylinder("Sleeve cuff", (0, 0, 0.143), 0.075, 0.018, p.trim, 0.003, upper)
    ring("Contrast binding", (0, 0, 0.141), 0.074, 0.0026, p.paper, upper)
    cylinder("Motor mount", (0, 0, 0.173), 0.053, 0.071, p.rubber, 0.004, upper)
    cylinder("Cable cover", (0, 0, 0.222), 0.057, 0.107, p.shell, 0.009, upper, top=0.046)
    cylinder("Motor seal", (0, 0, 0.183), 0.058, 0.009, p.steel, 0.002, upper)
    ring("Signal trim", (0, 0, 0.252), 0.048, 0.0021, p.red, upper)
    cylinder("Link", (0, 0, 0.27), 0.044, 0.061, p.ink, 0.004, upper)
    rotary(p, fore, 0, 0.058)
    cylinder("Forearm mount", (0, 0, 0.047), 0.044, 0.035, p.ink, 0.003, fore)
    cylinder("Metal ring", (0, 0, 0.067), 0.049, 0.014, p.steel, 0.003, fore)
    profile(
        "Forearm shroud",
        (0, 0, 0),
        [
            (0.07, 0.044, 0.044),
            (0.079, 0.051, 0.051),
            (0.107, 0.054, 0.053),
            (0.142, 0.052, 0.048),
            (0.206, 0.043, 0.041),
            (0.231, 0.041, 0.04),
            (0.24, 0.036, 0.037),
        ],
        p.shell,
        fore,
        n=0.83,
    )
    for s in (-1, 1):
        box("Service port", (s * 0.052, 0, 0.114), (0.003, 0.021, 0.042), p.ink, 0.0014, fore)
        for j in range(3):
            box(
                "Cooling slit",
                (s * 0.054, 0, 0.104 + j * 0.009),
                (0.002, 0.015, 0.003),
                p.steel,
                0.0008,
                fore,
            )
        wire(
            "Casing seam",
            [(s * x, 0, z) for z, x in [(0.139, 0.052), (0.207, 0.043), (0.227, 0.041)]],
            0.00068,
            p.dark,
            fore,
        )
    cylinder("Wrist housing", (0, 0, 0.25), 0.038, 0.038, p.ink, 0.004, fore)
    cylinder("Wrist trim", (0, 0, 0.25), 0.039, 0.007, p.red, 0.0015, fore)
    cylinder("Adapter", (0, 0, 0.28), 0.032, 0.039, p.steel, 0.004, fore)
    rotary(p, fore, FORE, 0.041)
    cylinder("End flange", (0, 0, WRIST - 0.027), 0.031, 0.026, p.steel, 0.002, hand)
    cylinder("Force sensor", (0, 0, WRIST - 0.039), 0.035, 0.016, p.ink, 0.002, hand)
    ring("Wrist LED", (0, 0, WRIST - 0.041), 0.034, 0.0014, p.ice, hand)
    box("Gripper casing", (0, 0, 0.078), (0.128, 0.051, 0.039), p.shell, 0.008, hand)
    box("Linear actuator", (0, 0, 0.058), (0.127, 0.047, 0.017), p.ink, 0.003, hand)
    box("Sensor panel", (0, -0.026, 0.078), (0.056, 0.003, 0.016), p.ink, 0.0015, hand)
    for j in range(3):
        box(
            "Jaw feedback",
            (-0.019 + j * 0.007, -0.028, 0.078),
            (0.003, 0.001, 0.006),
            p.go,
            0.0004,
            hand,
        )
    lettering("R K", (0.011, -0.028, 0.078), 0.009, p.paper, hand, font="plex")
    jaws = []
    for s in (-1, 1):
        jaw = group("Finger", parent=hand)
        jaws.append(jaw)
        box("Slide", (-s * 0.007, 0, 0.046), (0.028, 0.039, 0.014), p.dark, 0.002, jaw)
        box("Anodised finger", (s * 0.008, 0, 0.02), (0.011, 0.034, 0.062), p.ink, 0.002, jaw)
        box("Food contact", (s * 0.002, 0, 0.001), (0.005, 0.036, 0.021), p.rubber, 0.0015, jaw)
        for k in range(4):
            box("Tread", (0, 0, -0.006 + k * 0.0045), (0.0018, 0.032, 0.0019), p.dark, 0.0007, jaw)
        for zz in (0.009, 0.034):
            cylinder(
                "Pivot pin", (s * 0.008, -0.017, zz), 0.003, 0.002, p.steel, 0, jaw, FRONT, seg=8
            )
    return upper, fore, hand, jaws


class Robot:
    def __init__(self, p):
        self.body = group("RoBoKfc", (0, BODY_Y, 0))
        uniform(p, self.body)
        self.head = sensor_head(p, self.body)
        self.arms = {s: arm(p, s, self.body) for s in (-1, 1)}

    def reach(self, side, target, gap, yaw=0):
        """target is the centre between the rubber pads, gap is the full opening."""
        upper, fore, hand, jaws = self.arms[side]
        a = Vector((side * SHOULDER_X, 0, SHOULDER_Z))
        grip = Vector(target) - self.body.location
        b = grip + Vector((0, 0, WRIST))
        axis = (b - a).normalized()
        d = (b - a).length
        if not abs(UPPER - FORE) < d < UPPER + FORE:
            raise ValueError(f"Hand target out of reach: {target} at {d:.3f} m")
        axial = (UPPER**2 - FORE**2 + d * d) / (2 * d)
        pole = Vector((side * 0.81, 0.71, -0.94))
        normal = (pole - axis * axis.dot(pole)).normalized()
        elbow = a + axial * axis + sqrt(UPPER**2 - axial**2) * normal
        orient(upper, a, elbow)
        orient(fore, elbow, b)
        hand.location = grip
        hand.rotation_euler.z = yaw
        for s, jaw in zip((-1, 1), jaws, strict=True):
            jaw.location.x = s * gap * 0.5
