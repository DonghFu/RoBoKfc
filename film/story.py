"""Continuous action within each station, edited across eight fixed camera angles."""

from itertools import pairwise
from math import cos, pi, sin

from mathutils import Vector

from food import CROWN_Z, FILLET_Z, crown, fillet, fries_box, heel, wrapper
from geometry import box, cylinder, group, lettering, orient
from kitchen import Fryer, cup
from robot import Robot
from timeline import cut_for


def s_curve(t, a, b):
    u = min(1, max(0, (t - a) / (b - a)))
    return u**3 * (10 - 15 * u + 6 * u * u)


def mix(a, b, u):
    return a + (b - a) * u


def path(t, points):
    result = points[0][1]
    for (a, va), (b, vb) in pairwise(points):
        if t < b:
            return mix(va, vb, s_curve(t, a, b))
        result = vb
    return result


def handoff(t, src, dst, times, height):
    """Gripper raises a held object, traverses the counter and sets it down."""
    a, b, c, d = times
    tr = s_curve(t, a + 0.21, c)
    v = src.lerp(dst, tr)
    v.z = path(t, [(a, src.z), (b, height), (c - 0.4, height), (d, dst.z)])
    return v


class Shift:
    def __init__(self, p, camera):
        self.cam = camera
        self.p = p
        self.robot = Robot(p)
        self.stations = {}

    def set_station(self, stage):
        for key, g in self.stations.items():
            g.location.z = 0 if stage == key else -15
        if "Fry" in self.stations and stage != "Fry":
            self.fryer.heat.data.energy = 0
            for e, gold, _ in self.fryer.palettes:
                e.color = gold
        if stage in self.stations:
            return
        g = self.stations[stage] = group(stage)
        p = self.p
        if stage == "Fry":
            self.fryer = Fryer(p, g)
            box("Prep board", (0.233, -0.13, 0.011), (0.378, 0.353, 0.022), p.lip, 0.01, g)
            box("Bun paper", (0.228, -0.135, 0.023), (0.317, 0.25, 0.001), p.paper, 0, g)
            crown(p, (0.217, -0.17, 0.024), g)
            heel(p, (0.341, -0.083, 0.024), g)
            cup(p, (0.423, 0.083, 0.001), g)
            box("Cloth", (0.448, -0.206, 0.01), (0.09, 0.19, 0.02), p.trim, 0.006, g)
        if stage == "Build":
            box("Cutting board", (0, -0.125, 0.01), (0.777, 0.4, 0.02), p.lip, 0.009, g)
            box("Board trim", (0, -0.325, 0.01), (0.75, 0.001, 0.006), p.red, 0, g)
            self.base = Vector((0, -0.107, 0.022))
            self.chicken = Vector((0.239, -0.041, 0.035))
            self.top = Vector((-0.225, -0.042, 0.021))
            cylinder("Plate", (0.239, -0.041, 0.027), 0.106, 0.014, p.steel, 0.005, g)
            cylinder("Liner", (0.239, -0.041, 0.034), 0.095, 0.001, p.paper, 0, g)
            wrapper(p, (0, -0.107, 0.021), g)
            heel(p, self.base, g)
            self.fillet = fillet(p, self.chicken, g)
            self.crown = crown(p, self.top, g)
            cup(p, (0.454, 0.031, 0.001), g)
            fries_box(p, (-0.441, -0.041, 0.001), g, 0.21)
            for i in range(3):
                box(
                    "Condiment pack",
                    (-0.323 + i * 0.032, -0.241, 0.024),
                    (0.03, 0.059, 0.007),
                    p.red,
                    0.002,
                    g,
                    (0, 0, 0.08 - 0.12 * i),
                )
                lettering(
                    "KFC",
                    (-0.323 + i * 0.032, -0.241, 0.028),
                    0.014,
                    p.paper,
                    g,
                    (0, 0, 0.08 - 0.12 * i),
                    font="bitter",
                )
        if stage == "Serve":
            tray = self.tray = group("Serving tray", parent=g)
            box("Tray bottom", (0, 0, 0.008), (0.51, 0.325, 0.015), p.red, 0.007, tray)
            for s in [-1, 1]:
                box("Lip", (0, s * 0.157, 0.017), (0.50, 0.012, 0.027), p.red, 0.005, tray)
                box("Lip", (s * 0.248, 0, 0.017), (0.014, 0.32, 0.029), p.red, 0.006, tray)
                box("Tab", (s * 0.258, 0.035, 0.029), (0.039, 0.112, 0.021), p.ink, 0.006, tray)
            box("Liner", (0, 0, 0.016), (0.48, 0.298, 0.001), p.paper, 0.0003, tray)
            for i in range(3):
                box(
                    "Print",
                    (i * 0.012 - 0.18, -0.12, 0.017),
                    (0.006, 0.031, 0.0003),
                    p.pack,
                    0,
                    tray,
                )
            lettering("RoBoKfc", (0.155, -0.119, 0.0175), 0.024, p.ink, tray, (0, 0, 0))
            wrapper(p, (0, -0.046, 0.018), tray)
            heel(p, (0, -0.046, 0.019), tray)
            fillet(p, (0, -0.046, 0.019 + FILLET_Z), tray)
            crown(p, (0, -0.046, 0.019 + CROWN_Z), tray)
            fries_box(p, (-0.155, 0.036, 0.017), tray, 0.20)
            cup(p, (0.155, 0.043, 0.017), tray, angle=-0.11)
            for j in range(2):
                box(
                    "Dipping sauce",
                    (j * 0.068 - 0.035, 0.09, 0.033),
                    (0.062, 0.043, 0.033),
                    p.lip,
                    0.006,
                    tray,
                )
                box(
                    "Lid",
                    (j * 0.068 - 0.035, 0.09, 0.051),
                    (0.065, 0.045, 0.003),
                    p.pack,
                    0.001,
                    tray,
                )
                lettering(
                    "KFC",
                    (j * 0.068 - 0.035, 0.09, 0.053),
                    0.021,
                    p.paper,
                    tray,
                    (0, 0, 0),
                    font="bitter",
                )

    def fry(self, t):
        r = self.robot
        self.set_station("Fry")
        self.fryer.heat.data.energy = 3.1
        dip = s_curve(t, 1.4, 3.57)
        lift = s_curve(t, 5.55, 6.61)
        shake = s_curve(t, 6.5, 6.95) * (1 - s_curve(t, 7.78, 8.36))
        holding = dip - lift
        height = (
            0.151
            + 0.017 * s_curve(t, 0.56, 1.46)
            - 0.151 * dip
            + 0.165 * lift
            + 0.0032 * sin(t * 8) * holding
            + 0.011 * sin(t * 17) * shake
        )
        x = 0.0025 * sin(5 * t) * holding + 0.010 * sin(t * 13) * shake
        y = 0.003 * cos(6 * t) * holding + 0.008 * shake * cos(t * 12)
        foam = s_curve(t, 2.59, 3.11) * (1 - s_curve(t, 5.94, 7.03))
        target = self.fryer.lift(t, height, x, y, foam)
        r.head.rotation_euler = (
            0.071 + 0.366 * s_curve(t, 0.25, 1.76) + 0.101 * holding,
            0.009 * cos(t * 3),
            -0.48 * s_curve(t, 0.38, 1.67),
        )
        r.reach(-1, target, 0.035)
        r.reach(
            1,
            (
                0.269 + 0.029 * dip,
                0.027 + 0.011 * sin(t * 1.42),
                0.117 + 0.038 * lift + 0.028 * cos(t * 1.34),
            ),
            0.074,
            0.21,
        )

    def build(self, t):
        self.set_station("Build")
        r = self.robot
        cutlet = handoff(
            t,
            self.chicken,
            self.base + Vector((0, 0, FILLET_Z)),
            (9.58, 10.53, 11.64, 12.16),
            0.145,
        )
        bun = handoff(
            t, self.top, self.base + Vector((0, 0, CROWN_Z)), (14.27, 15.09, 16.12, 16.95), 0.191
        )
        self.fillet.location = cutlet
        self.crown.location = bun
        self.crown.scale.z = 1 - 0.055 * s_curve(t, 16.89, 17.04) * (1 - s_curve(t, 17.27, 17.57))
        r.head.rotation_euler = (
            0.5 + 0.046 * cos(t * 1.43),
            0,
            path(
                t,
                [
                    (8.5, 0.419),
                    (9.6, 0.43),
                    (11.45, 0),
                    (12.36, 0),
                    (13.62, -0.47),
                    (14.66, -0.46),
                    (16.38, 0),
                ],
            ),
        )
        # The grasp gap changes only on contact and release.
        right = path(t, [(8.5, 0.155), (9.18, 0), (12.5, 0), (13.47, 0.15)])
        left = path(t, [(12.74, 0.163), (13.95, 0), (17.4, 0), (18.46, 0.148)])
        grip_r = path(t, [(9.18, 0.17), (9.54, 0.131), (12.2, 0.131), (12.5, 0.169)])
        grip_l = path(t, [(13.97, 0.167), (14.26, 0.13), (17.05, 0.13), (17.38, 0.171)])
        hand_r = cutlet + Vector(
            (0.205 * s_curve(t, 12.6, 13.91), 0.087 * s_curve(t, 12.58, 13.68), 0.015 + right)
        )
        hand_l = bun + Vector(
            (
                -0.113 * s_curve(t, 17.65, 18.66),
                0.074 * (1 - s_curve(t, 12.45, 13.78)),
                0.016 + left,
            )
        )
        r.reach(1, hand_r, grip_r)
        r.reach(-1, hand_l, grip_l)

    def serve(self, t):
        self.set_station("Serve")
        r = self.robot
        forward = s_curve(t, 18.91, 21.55)
        detach = s_curve(t, 21.57, 22.03)
        lift = s_curve(t, 22.03, 22.92)
        self.tray.location = (0, 0.019 - 0.211 * forward, 0)
        r.head.rotation_euler = (
            0.41 - 0.354 * s_curve(t, 19.21, 21.19) + 0.18 * sin(pi * s_curve(t, 21.25, 22.43)),
            0,
            0.028 * cos(t * 2.1),
        )
        for s in (-1, 1):
            offset = Vector((s * (0.258 + 0.093 * lift), 0.035 + 0.122 * lift, 0.03 + 0.131 * lift))
            r.reach(s, self.tray.location + offset, 0.039 + 0.055 * detach)

    def frame(self, t):
        if t < 8.5:
            self.fry(t)
        elif t < 18.5:
            self.build(t)
        else:
            self.serve(t)
        _, _, _, loc, focus, mm, stop = cut_for(t)
        orient(self.cam, loc, focus, "-Z")
        data = self.cam.data
        data.lens = mm
        data.dof.focus_distance = (Vector(loc) - Vector(focus)).length
        data.dof.aperture_fstop = stop
