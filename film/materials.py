"""Shared materials for the robot, worktops and ingredients."""

from geometry import material as paint


class Palette:
    def __init__(self):
        self.shell = paint("Ceramic white", "e0e5eb", 0.27, 0.18, coat=0.32)
        self.lip = paint("Warm white ABS", "efede6", 0.28, 0.07, coat=0.21)
        self.ink = paint("Black anodised", "22252c", 0.31, 0.65)
        self.rubber = paint("Elastomer jaw pads", "181a1f", 0.59, noise=(400, 0.24, 0.00035, None))
        self.steel = paint("Machined steel", "aeb5bc", 0.3, 0.84)
        self.dark = paint("Graphite", "525962", 0.34, 0.8)
        self.chrome = paint("Polished steel", "d9dfe0", 0.17, 0.94)
        self.worktop = paint(
            "Brushed stainless steel", "a8b0b5", 0.36, 0.78, noise=(290, 0.065, 0.00011, "bec4c8")
        )
        self.lens = paint("Polycarbonate visor", "0b121c", 0.16, 0.51, coat=0.4)
        self.blue = paint("Optical filter", "103751", 0.13, 0.58, coat=0.6)
        self.ice = paint("Sensor illumination", "56dcff", 0.21, 0.25, glow=2.6)
        self.go = paint("Service light", "55ffaf", 0.25, glow=2.2)
        self.hot = paint("Heater light", "ff5525", 0.25, glow=2.5)
        self.bulb = paint("Fluorescent diffuser", "f3f8ff", 0.28, glow=3.7)
        self.warm = paint("Heat lamp", "ffce81", 0.25, glow=5.5)
        self.cloth = paint(
            "Twill / red", "a40720", 0.74, sheen=0.1, noise=(760, 0.32, 0.00038, "dd0b24")
        )
        self.trim = paint("Twill / dark red", "850b1d", 0.65, sheen=0.1)
        self.apron = paint(
            "Canvas / black", "11141b", 0.72, sheen=0.15, noise=(790, 0.3, 0.0004, "303139")
        )
        self.stitch = paint("Topstitch", "555761", 0.73)
        self.red = paint("Signal red", "d60b26", 0.28, 0.1, coat=0.15)
        self.light = paint("Glaze", "dcdfde", 0.22, 0.06, coat=0.3)
        self.paper = paint("Paper", "faf6eb", 0.7)
        self.pack = paint("Card stock", "da0925", 0.52)
        self.brown = paint("Unbleached kraft", "bd9065", 0.63, noise=(170, 0.1, 0.00011, "cfaf8a"))
        self.oil = paint(
            "Fryer", "a55a16", 0.18, 0.48, coat=0.35, noise=(82, 0.19, 0.0014, "d68d1b")
        )
        self.froth = paint(
            "Hot foam", "c88319", 0.10, 0.40, coat=0.40, noise=(154, 0.18, 0.0002, "ffdb8a")
        )
        self.drop = paint("Oil drops", "c9892c", 0.09, 0.58, coat=0.5)
        for skin in (self.froth, self.drop):
            group = skin.node_tree
            surf = group.nodes["Principled BSDF"]
            layer = group.nodes.new("ShaderNodeLayerWeight")
            layer.inputs["Blend"].default_value = 0.56
            comb = group.nodes.new("ShaderNodeMixShader")
            transparent = group.nodes.new("ShaderNodeBsdfTransparent")
            group.links.new(layer.outputs["Fresnel"], comb.inputs[0])
            group.links.new(transparent.outputs[0], comb.inputs[1])
            group.links.new(surf.outputs[0], comb.inputs[2])
            group.links.new(comb.outputs[0], group.nodes["Material Output"].inputs[0])
        self.fries = [
            paint("Fries", a, 0.46, coat=0.12, noise=(170, 0.22, 0.0004, b))
            for a, b in [("dd7e0a", "ffcf4d"), ("cd650c", "ffb730"), ("df8b04", "ffc22c")]
        ]
        self.toast = paint(
            "Brioche", "913905", 0.39, coat=0.13, noise=(75, 0.24, 0.00085, "eb9a31")
        )
        self.crumb = paint("Bun edge", "daa04e", 0.61, noise=(260, 0.3, 0.0004, "ffe398"))
        self.seed = paint("Sesame", "f8e49f", 0.51)
        self.crust = [
            paint("Crumb coating", a, 0.53, noise=(200, 0.67, 0.0017, b))
            for a, b in [("8c3410", "d0791d"), ("aa4914", "ed9a28"), ("ce6b16", "ffc452")]
        ]
        self.lettuce = [
            paint("Leaf", a, 0.48, coat=0.08, noise=(111, 0.19, 0.00059, b))
            for a, b in [("3e8120", "a5c928"), ("78a620", "d1e945"), ("367420", "7db613")]
        ]
        self.tomato = paint(
            "Tomato", "c6240b", 0.31, coat=0.18, noise=(130, 0.09, 0.0004, "f95126")
        )
        self.sauce = paint("Mayonnaise", "ffefc9", 0.32, coat=0.17)
