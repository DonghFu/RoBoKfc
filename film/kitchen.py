"""Stainless pass, heat lamps, fry station and the props around the robot."""

from math import cos, pi, sin
from random import Random

from geometry import (
    FRONT,
    ball,
    box,
    cylinder,
    grid,
    group,
    lamp,
    lettering,
    material,
    profile,
    ring,
    wire,
)


def cup(p, loc, parent, stacked=0, angle=0):
    c = group("Drink", loc, parent, (0, 0, angle))
    cylinder("Cup wall", (0, 0, 0.069), 0.037, 0.137, p.paper, 0.001, c, top=0.049)
    for start in (-1.08, 0.70, 2.05, 3.83):

        def stripe(u, v, start=start):
            t = start + 0.38 * u
            return (0.0374 + 0.012 * v) * sin(t), -(0.0374 + 0.012 * v) * cos(t), 0.001 + 0.135 * v

        grid("Cup artwork", 10, 1, stripe, p.pack, parent=c)
    lettering("KFC", (0, -0.044, 0.071), 0.032, p.ink, c, (1.48, 0, 0), font="bitter")
    ring("Base lip", (0, 0, 0.0025), 0.036, 0.0018, p.paper, c)
    if stacked:
        cylinder(
            "Sleeve", (0, 0, 0.136 + 0.004 * stacked), 0.047, 0.008 * stacked, p.pack, 0.002, c
        )
        for i in range(stacked + 1):
            cylinder("Rolled edge", (0, 0, 0.136 + 0.008 * i), 0.051, 0.003, p.paper, 0.001, c)
    else:
        cylinder("Lid", (0, 0, 0.138), 0.051, 0.009, p.lip, 0.002, c)
        cylinder("Lid inner", (0, 0, 0.143), 0.046, 0.006, p.lip, 0.002, c, top=0.044)
        ring("Lid rim", (0, 0, 0.146), 0.041, 0.0019, p.lip, c)
        cylinder("Straw", (0.008, 0, 0.179), 0.0037, 0.086, p.pack, 0.0004, c, (0, 0.19, 0))
        cylinder("Straw hole", (0.0161, 0, 0.2212), 0.0029, 0.001, p.ink, 0, c, (0, 0.19, 0))
    return c


def dispenser(p, loc, mat, parent):
    b = group("Sauce bottle", loc, parent)
    profile(
        "Squeeze bottle",
        (0, 0, 0),
        [
            (0, 0.029, 0.029),
            (0.006, 0.033, 0.033),
            (0.141, 0.033, 0.033),
            (0.15, 0.031, 0.031),
            (0.157, 0.022, 0.022),
            (0.16, 0.018, 0.018),
        ],
        mat,
        b,
        seg=28,
    )
    cylinder("Cap", (0, 0, 0.168), 0.023, 0.017, p.paper, 0.002, b, seg=24)
    cylinder("Nozzle", (0, 0, 0.197), 0.01, 0.043, p.paper, 0.001, b, top=0.002, seg=24)
    return b


def service_ticket(p, pos, par, angle):
    o = group("Order slip", pos, par, (0, angle, 0))
    box("Thermal paper", (0, 0, 0), (0.094, 0.001, 0.138), p.paper, 0, o)
    lettering("V50", (0, -0.001, 0.037), 0.034, p.ink, o, font="plex")
    for i in range(6):
        box("Text row", (-0.005, -0.001, -0.002 - 0.009 * i), (0.066, 0.0007, 0.002), p.dark, 0, o)


def wall(p):
    k = group("Kitchen")
    grout = material("Grout", "687278", 0.68)
    box("Back wall", (0, 1.64, 0.41), (5, 0.06, 3.2), grout, 0, k)
    for j in range(9):
        for i in range(-7, 8):
            box(
                "Tile",
                (i * 0.28 + 0.14 * (j % 2), 1.6, j * 0.14),
                (0.277, 0.019, 0.137),
                p.red if j == 4 else p.light,
                0.002,
                k,
            )
    box("Pass", (0, -0.312, -0.036), (3.2, 1.012, 0.072), p.worktop, 0.014, k)
    box("Pass skirt", (0, -0.795, -0.152), (3.12, 0.03, 0.21), p.steel, 0.003, k)
    box("Bottom shelf", (0, 1.292, -0.046), (4.8, 0.61, 0.08), p.steel, 0.007, k)
    box("Under counter cabinets", (0, 1.3, -0.42), (4.6, 0.52, 0.68), p.dark, 0.006, k)
    for x in [-1.2, -0.6, 0, 0.6, 1.2]:
        box("Door", (x, 1.034, -0.383), (0.593, 0.048, 0.6), p.steel, 0.007, k)
        box("Pull", (x, 0.997, -0.172), (0.31, 0.05, 0.028), p.ink, 0.003, k)
    for x in (-1.135, 1.135):
        for z in (0.383, 0.754):
            box("Open shelf", (x, 1.38, z), (1.45, 0.41, 0.038), p.steel, 0.005, k)
            box("Shelf skirt", (x, 1.175, z + 0.016), (1.45, 0.03, 0.052), p.steel, 0.003, k)
            box("Heat light", (x, 1.23, z - 0.023), (1.35, 0.05, 0.009), p.warm, 0.003, k)
            for sign in (-1, 1):
                box(
                    "Bracing",
                    (x + 0.676 * sign, 1.537, z - 0.104),
                    (0.035, 0.106, 0.205),
                    p.steel,
                    0.003,
                    k,
                )
        for i in range(6):
            xpos = x + 0.115 * (i - 2.5)
            cup(p, (xpos, 1.29, 0.405), k, stacked=11 - 2 * (i % 3))
            for j in range(2 + i % 3):
                box(
                    "Folded cartons",
                    (xpos, 1.285, 0.79 + j * 0.045),
                    (0.103, 0.174, 0.043),
                    p.brown if j % 2 else p.paper,
                    0.006,
                    k,
                )
    for i in range(3):
        service_ticket(p, (0.55 + 0.112 * i, 1.145, 0.331), k, -0.04 + 0.04 * i)
    box("Extractor hood", (0, 1.32, 1.08), (4.6, 0.64, 0.178), p.worktop, 0.007, k)
    box("Exhaust", (0, 1.46, 0.887), (1.45, 0.21, 0.242), p.dark, 0.004, k)
    for i in range(-16, 17):
        box(
            "Hood baffle",
            (i * 0.043, 1.325, 0.888),
            (0.029, 0.032, 0.21),
            p.steel,
            0.004,
            k,
            (0, 0.26, 0),
        )
    box("Hood fluorescent", (0, 1.073, 0.982), (1.6, 0.045, 0.017), p.bulb, 0.004, k)
    # Cook-and-hold cabinet with controls and reflections.
    case = group("Hot holding unit", (-0.303, 1.141, 0), k)
    box("Oven", (0, 0.146, 0.312), (0.848, 0.436, 0.623), p.worktop, 0.013, case)
    box("Fascia", (0, -0.086, 0.52), (0.787, 0.038, 0.13), p.ink, 0.006, case)
    for i in range(4):
        x = -0.30 + i * 0.198
        box("Touch pad", (x, -0.108, 0.521), (0.159, 0.012, 0.09), p.dark, 0.005, case)
        box("Screen", (x, -0.116, 0.535), (0.108, 0.005, 0.036), p.lens, 0.003, case)
        lettering("HOLD", (x, -0.119, 0.535), 0.022, p.hot, case, font="plex")
        for j in range(4):
            cylinder(
                "Function button",
                (x - 0.038 + 0.025 * j, -0.117, 0.494),
                0.007,
                0.004,
                p.go if not j else p.steel,
                0.0006,
                case,
                FRONT,
                seg=12,
            )
    for j in range(4):
        z = 0.078 + 0.102 * j
        box("Drawer", (0, -0.09, z), (0.777, 0.045, 0.094), p.ink, 0.005, case)
        for i in (-1, 1):
            box(
                "Food pan",
                (0.192 * i, -0.12, z - 0.006),
                (0.368, 0.045, 0.069),
                p.steel,
                0.009,
                case,
            )
            box("Pull", (0.192 * i, -0.168, z), (0.111, 0.06, 0.03), p.rubber, 0.006, case)
    for i in range(5):
        dispenser(p, (0.44 + 0.085 * i, 1.1, 0.001), [p.red, p.sauce, p.ink][i % 3], k)
    for s in (-1, 1):
        box("Side return", (s * 1.9, 0.5, 0.44), (0.05, 4, 3), p.steel, 0.005, k)
        box("Ceiling strip", (s * 0.76, 0.1, 1.71), (0.234, 2, 0.047), p.bulb, 0.006, k)
    for i in range(3):
        dispenser(p, (0.598 + i * 0.087, 0.09, 0.001), [p.red, p.sauce, p.red][i], k)
        cup(p, (-0.604 - i * 0.119, 0.079, 0.001), k, stacked=6 + 4 * i)
    for s in (-1, 1):
        for j in range(3):
            box(
                "Takeout carton",
                (s * 0.713, -0.21, 0.032 + 0.062 * j),
                (0.2, 0.155, 0.061),
                p.brown,
                0.009,
                k,
                (0, 0, 0.053 * j),
            )
            box(
                "Band",
                (s * 0.713, -0.288, 0.032 + 0.062 * j),
                (0.068, 0.003, 0.061),
                p.pack,
                0,
                k,
                (0, 0, 0.053 * j),
            )
    box("Ceiling", (0, 0, 1.774), (5, 5, 0.065), p.light, 0.002, k)
    box("Floor", (0, 0, -0.86), (5, 5, 0.06), p.dark, 0, k)
    return k


def lighting():
    # Rectangular emitters also provide long highlights on steel and the visor.
    lamp("Ceiling panel", (-0.58, -0.415, 1.618), (0, 0, 0.15), 32, 1.23, (1, 0.965, 0.914), 0.47)
    lamp("Strip over pass", (0.56, -0.1, 1.595), (0, 0, 0.26), 24, 1.38, (0.88, 0.94, 1), 0.29)
    lamp("Extraction hood", (0, 0.865, 1.05), (0, 0.02, 0.43), 23, 1.16, (0.79, 0.88, 1), 0.17)
    lamp("Counter bounce", (-0.46, -1.48, 0.79), (0, 0.295, 0.304), 16, 1.18, (1, 0.95, 0.87), 0.9)
    lamp("Back prep", (0.38, 0.69, 1.21), (0.25, 1.279, 0.185), 35, 1.7, (1, 0.9, 0.82), 0.38)
    lamp("Side window", (1.51, -0.354, 0.772), (0, 0, 0.275), 21, 0.68, (0.71, 0.81, 1), 0.93)


class Fryer:
    """A wire basket moved by its handle, over a shallow, reflective oil surface."""

    cx, cy, surface = -0.232, -0.168, 0.089

    def __init__(self, p, stage):
        self.stage = stage
        kettle = group("Fryer", (self.cx, self.cy, 0), stage)
        for s in (-1, 1):
            box(
                "Fryer well", (s * 0.149, 0, 0.056), (0.022, 0.435, 0.112), p.worktop, 0.005, kettle
            )
            box("Fryer rail", (s * 0.149, 0, 0.111), (0.032, 0.437, 0.014), p.steel, 0.005, kettle)
            box("Fryer wall", (0, s * 0.201, 0.055), (0.291, 0.035, 0.11), p.steel, 0.004, kettle)
            box("Fryer rim", (0, s * 0.201, 0.11), (0.308, 0.038, 0.016), p.chrome, 0.005, kettle)
        box(
            "Oil temperature control",
            (0, -0.221, 0.059),
            (0.253, 0.015, 0.078),
            p.ink,
            0.005,
            kettle,
        )
        lettering("FRY", (-0.082, -0.23, 0.06), 0.024, p.paper, kettle, font="plex")
        for x in (0, 0.064):
            cylinder("Knob", (x, -0.232, 0.057), 0.025, 0.019, p.steel, 0.002, kettle, FRONT)
            cylinder("Knob face", (x, -0.241, 0.057), 0.022, 0.008, p.ink, 0.001, kettle, FRONT)
            box("Pointer", (x, -0.246, 0.071), (0.002, 0.001, 0.012), p.paper, 0, kettle)
        for z, ma in [(0.048, p.go), (0.071, p.hot)]:
            cylinder("Status", (0.102, -0.23, z), 0.005, 0.003, ma, 0.0005, kettle, FRONT, seg=16)
        box("Oil", (0, 0, self.surface - 0.032), (0.284, 0.38, 0.064), p.oil, 0.004, kettle)
        self.ripples = group("Oil texture coordinates", parent=kettle)
        for item in p.oil.node_tree.nodes:
            if item.type == "TEX_COORD":
                item.object = self.ripples
        self.basket = b = group("Wire basket", (0, 0, 0.155), kettle)
        rng = Random(73)

        def rails(z, w=0.106, d=0.141):
            wire(
                "Perimeter",
                [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)],
                0.0022,
                p.chrome,
                b,
                True,
            )

        rails(0, 0.091, 0.13)
        rails(0.058, 0.099, 0.136)
        rails(0.116)
        rails(0.109, 0.105, 0.14)
        for j in range(-11, 12):
            x = j * 0.0094
            wire(
                "Wire",
                [(x, -0.141, 0.116), (0.86 * x, -0.13, 0), (0.86 * x, 0.13, 0), (x, 0.141, 0.116)],
                0.00075,
                p.chrome,
                b,
                quality=1,
            )
        for j in range(-15, 16):
            y = j * 0.0092
            wire(
                "Wire",
                [
                    (-0.106, y, 0.116),
                    (-0.091, 0.92 * y, 0),
                    (0.091, 0.92 * y, 0),
                    (0.106, y, 0.116),
                ],
                0.00076,
                p.chrome,
                b,
                quality=1,
            )
        for j in range(1, 12):
            z = j * 0.0094
            w, d = 0.091 + 0.015 * z / 0.116, 0.13 + 0.011 * z / 0.116
            wire(
                "Weft",
                [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)],
                0.00073,
                p.chrome,
                b,
                True,
                quality=1,
            )
        for s in (-1, 1):
            wire(
                "Wire arm",
                [
                    (s * 0.045, 0.132, 0.013),
                    (s * 0.046, 0.147, 0.119),
                    (s * 0.013, 0.203, 0.174),
                    (s * 0.01, 0.307, 0.174),
                ],
                0.0042,
                p.chrome,
                b,
            )
        box("Ferrule", (0, 0.15, 0.107), (0.122, 0.011, 0.036), p.steel, 0.004, b)
        box("Basket handle", (0, 0.261, 0.174), (0.035, 0.121, 0.033), p.rubber, 0.009, b)
        for y in (0.205, 0.317):
            box("End band", (0, y, 0.174), (0.038, 0.009, 0.036), p.red, 0.004, b)
        for i in range(7):
            box(
                "Handle ribs",
                (0, 0.229 + 0.011 * i, 0.174),
                (0.0355, 0.004, 0.034),
                p.ink,
                0.0019,
                b,
            )
        # A shallow pile of fries in several crossing layers.
        for layer in range(6):
            for i in range(3):
                for j in range(13):
                    x = (j - 6) * 0.0124 + rng.uniform(-0.003, 0.003)
                    y = (i - 1) * 0.081 + rng.uniform(-0.008, 0.008)
                    z = 0.009 + layer * 0.010 + rng.uniform(0, 0.0036)
                    box(
                        "Fries",
                        (x, y, z),
                        (0.010, 0.073 + 0.004 * (j % 4), 0.01),
                        rng.choice(p.fries),
                        0.0015,
                        b,
                        (rng.uniform(-0.119, 0.119), 0, rng.uniform(-0.36, 0.36)),
                    )
        for _ in range(42):
            x, y = rng.uniform(-0.055, 0.055), rng.uniform(-0.082, 0.082)
            box(
                "Golden fries",
                (x, y, 0.072 + rng.uniform(-0.003, 0.006)),
                (0.01, 0.084, 0.01),
                rng.choice(p.fries),
                0.0013,
                b,
                (rng.uniform(-0.29, 0.29), 0.12, rng.random() * pi),
            )
        self.bubbles = []
        for i in range(1080):
            x = rng.uniform(-0.111, 0.111)
            y = rng.uniform(-0.149, 0.149)
            r = rng.uniform(0.0011, 0.0052)
            obj = ball(
                "Bubble", (x, y, self.surface), 1.0, p.froth if i % 3 else p.drop, kettle, seg=10
            )
            self.bubbles.append((obj, r, rng.random(), rng.uniform(2.8, 6.1), x, y))
        self.drops = []
        for _ in range(151):
            x, y = rng.uniform(-0.087, 0.087), rng.uniform(-0.12, 0.12)
            r = rng.uniform(0.0012, 0.0029)
            o = ball("Drain", (x, y, 0), (r, r, r * 1.45), p.drop, kettle, seg=10)
            self.drops.append((o, rng.uniform(5.87, 8.34), rng.random()))
        self.palettes = []
        from geometry import color

        for m, tone in zip(p.fries, ["fff2c6", "ffe7a9", "f4ce77"], strict=True):
            ramp = next(n for n in m.node_tree.nodes if n.type == "VALTORGB").color_ramp
            for e in ramp.elements:
                self.palettes.append((e, tuple(e.color), color(tone)))
        self.heat = lamp(
            "Fryer task light",
            (-0.63, -0.21, 0.59),
            (-0.2, -0.16, 0.1),
            3.1,
            0.29,
            (1, 0.68, 0.34),
            0.19,
        )
        self.heat.parent = stage

    def lift(self, t, z, x, y, foam):
        cooked = min(1, max(0, (t - 3.13) / 2.28))
        for e, gold, pale in self.palettes:
            e.color = tuple(
                a + (b - a) * (1 - cooked) * 0.42 for a, b in zip(gold, pale, strict=True)
            )
        self.basket.location = (x, y, z)
        self.ripples.location = (0.003 * sin(11 * t), 0.002 * cos(9 * t), 0.04 * t)
        for o, r, phase, freq, bx, by in self.bubbles:
            age = (t * freq + phase) % 1
            rad = r * foam * (0.05 + sin(pi * age) ** 0.67)
            o.scale = (rad, rad, rad * 0.81)
            o.location = (
                bx + 0.002 * sin(22 * t + phase * 20),
                by + 0.004 * age,
                self.surface + rad * (age - 0.29) + 0.0006 * foam - 0.003 * (1 - foam),
            )
        for o, start, k in self.drops:
            age = t - start
            h = z - 0.002 - 4.905 * age * age
            o.location.z = h if age > 0 and h > self.surface else -0.02
            o.scale.z = 1 + 0.79 * k
        return (self.cx + x, self.cy + y + 0.261, z + 0.174)
