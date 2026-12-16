"""Shot boundaries in seconds, plus lens and tripod positions in metres."""

FPS = 24
DURATION = 24
# In, camera ID, action, position, point of interest, focal length, f-stop.
CUTS = [
    (0, "FRONT", "Hold the basket", (-0.19, -1.68, 0.86), (-0.016, 0.048, 0.397), 34, 3.5),
    (2.5, "FRYER", "Lower basket", (-0.62, -0.69, 0.889), (-0.224, -0.130, 0.114), 45, 5.6),
    (5.5, "SIDE", "Lift and drain", (0.141, -0.948, 0.524), (-0.232, -0.126, 0.218), 42, 5.6),
    (8.5, "PREP", "Place fillet", (0.254, -0.665, 1.061), (0.044, -0.079, 0.099), 44, 5.6),
    (13, "BENCH", "Lift the bun", (-0.243, -0.861, 0.492), (-0.09, -0.076, 0.119), 46, 5.6),
    (16.25, "MACRO", "Close burger", (0.22, -0.61, 0.296), (0, -0.10, 0.107), 55, 6.3),
    (18.5, "PASS", "Serve order", (0.09, -1.695, 0.8), (0, 0.044, 0.38), 32.5, 3.5),
    (21.5, "TRAY", "Order ready", (-0.31, -1.024, 0.386), (0, -0.18, 0.087), 41, 4.8),
]


def cut_for(t):
    return next(c for c in reversed(CUTS) if c[0] <= t)
