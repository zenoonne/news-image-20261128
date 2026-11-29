"""Simplified world map for the 28 Nov 2026 front page.

Equirectangular projection of coarse lon/lat polygons into a pixel box.
No external data, no network: the outlines are hand-set points, good enough
to read as continents at 1000 px wide.
"""

# Coarse continental outlines: (lon, lat) rings.
CONTINENTS = [
    # North America
    [(-168, 65), (-160, 71), (-140, 70), (-120, 70), (-100, 73), (-80, 73),
     (-60, 60), (-55, 47), (-65, 45), (-70, 41), (-75, 35), (-81, 25),
     (-90, 29), (-97, 26), (-105, 22), (-115, 30), (-124, 34), (-128, 48),
     (-135, 58), (-150, 60), (-165, 62)],
    # Central America bridge
    [(-92, 16), (-84, 15), (-78, 9), (-83, 8), (-90, 13)],
    # Greenland
    [(-45, 60), (-20, 70), (-20, 82), (-45, 84), (-58, 76), (-55, 65)],
    # South America
    [(-81, 0), (-75, 10), (-60, 11), (-50, 2), (-35, -5), (-38, -15),
     (-48, -25), (-58, -38), (-65, -45), (-70, -55), (-75, -50), (-73, -40),
     (-71, -18), (-78, -5)],
    # Europe
    [(-10, 36), (-9, 44), (-2, 48), (2, 51), (5, 54), (8, 57), (12, 56),
     (18, 60), (25, 65), (30, 70), (40, 68), (45, 60), (42, 48), (30, 45),
     (24, 40), (15, 38), (12, 44), (3, 43)],
    # Africa
    [(-17, 15), (-16, 28), (-6, 36), (10, 37), (22, 33), (32, 31), (35, 22),
     (43, 12), (51, 12), (42, -2), (40, -15), (35, -24), (25, -34), (18, -34),
     (12, -18), (9, -1), (5, 5), (-8, 5), (-13, 9)],
    # Asia (main)
    [(30, 70), (60, 72), (90, 75), (120, 72), (150, 70), (170, 66),
     (160, 60), (145, 50), (140, 40), (122, 30), (110, 20), (100, 10),
     (95, 6), (92, 22), (80, 8), (72, 20), (60, 25), (56, 38), (48, 42),
     (40, 45), (35, 55)],
    # India peninsula
    [(68, 24), (72, 8), (78, 8), (88, 21), (80, 25)],
    # SE Asia / Indonesia
    [(95, 5), (120, 0), (140, -5), (130, -9), (110, -9), (100, -2)],
    # Japan
    [(130, 31), (136, 35), (142, 40), (145, 44), (140, 42), (133, 34)],
    # Britain + Ireland
    [(-10, 51), (-6, 58), (-2, 58), (1, 52), (-5, 50)],
    # Australia
    [(113, -22), (114, -35), (130, -32), (140, -38), (150, -37), (153, -27),
     (146, -17), (135, -12), (125, -14), (122, -19)],
    # New Zealand
    [(166, -46), (174, -41), (178, -38), (172, -38), (168, -43)],
]


def project(lon, lat, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    x = x0 + (lon + 180.0) / 360.0 * w
    y = y0 + (90.0 - lat) / 180.0 * h
    return x, y


def draw_map(draw, box, pins, ocean=(214, 228, 240), land=(233, 226, 204),
             coast=(142, 150, 156)):
    """pins: list of (number, lon, lat, label)."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=ocean)
    # faint graticule
    for lon in range(-150, 180, 30):
        a = project(lon, 90, box)
        b = project(lon, -90, box)
        draw.line([a, b], fill=(206, 219, 230), width=1)
    for lat in range(-60, 90, 30):
        a = project(-180, lat, box)
        b = project(180, lat, box)
        draw.line([a, b], fill=(206, 219, 230), width=1)
    for ring in CONTINENTS:
        pts = [project(lon, lat, box) for lon, lat in ring]
        draw.polygon(pts, fill=land, outline=coast)

    # de-overlap: enforce >= 18 px between pin centres, deterministic relaxation
    pos = [[project(lon, lat, box), num, label] for num, lon, lat, label in pins]
    for _ in range(40):
        moved = False
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                (xi, yi), (xj, yj) = pos[i][0], pos[j][0]
                dx, dy = xj - xi, yj - yi
                d = (dx * dx + dy * dy) ** 0.5
                if d < 19.0:
                    # push apart vertically, falling back to horizontal
                    need = (19.0 - d) / 2.0 + 0.5
                    if abs(dy) >= abs(dx):
                        s = 1 if dy >= 0 else -1
                        pos[i][0] = (xi, yi - s * need)
                        pos[j][0] = (xj, yj + s * need)
                    else:
                        s = 1 if dx >= 0 else -1
                        pos[i][0] = (xi - s * need, yi)
                        pos[j][0] = (xj + s * need, yj)
                    moved = True
        if not moved:
            break

    for (x, y), num, label in pos:
        draw.line([(x, y), (x0 + 4, y)], fill=(255, 255, 255), width=3)
        draw.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(178, 34, 34),
                     outline=(255, 255, 255), width=1)
    return pos