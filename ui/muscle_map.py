"""A simple front/back body figure as SVG. Dark red = primary, light red = secondary."""

PRIMARY, SECONDARY, OFF = "#b71c1c", "#ef9a9a", "#cfd8dc"

# (muscle, x, y, width, height) - x is measured from the middle of the body
FRONT = [("shoulders", -34, 42, 16, 16), ("shoulders", 18, 42, 16, 16),
         ("chest", -17, 46, 16, 24), ("chest", 1, 46, 16, 24),
         ("biceps", -36, 61, 13, 30), ("biceps", 23, 61, 13, 30),
         ("forearms", -40, 94, 12, 36), ("forearms", 28, 94, 12, 36),
         ("abdominals", -13, 73, 26, 46),
         ("quadriceps", -19, 126, 17, 58), ("quadriceps", 2, 126, 17, 58),
         ("calves", -17, 190, 13, 46), ("calves", 4, 190, 13, 46)]
BACK = [("shoulders", -34, 42, 16, 16), ("shoulders", 18, 42, 16, 16),
        ("back", -17, 44, 34, 66),
        ("triceps", -36, 61, 13, 30), ("triceps", 23, 61, 13, 30),
        ("forearms", -40, 94, 12, 36), ("forearms", 28, 94, 12, 36),
        ("glutes", -18, 113, 17, 24), ("glutes", 1, 113, 17, 24),
        ("hamstrings", -19, 140, 17, 46), ("hamstrings", 2, 140, 17, 46),
        ("calves", -17, 190, 13, 46), ("calves", 4, 190, 13, 46)]


def muscle_map(primary, secondary):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="240" height="270" '
             'viewBox="0 0 240 270"><rect width="240" height="270" fill="white"/>']
    for label, middle, shapes in (("Front", 60, FRONT), ("Back", 180, BACK)):
        parts.append(f'<circle cx="{middle}" cy="22" r="14" fill="{OFF}"/>')
        for muscle, x, y, width, height in shapes:
            color = (PRIMARY if muscle in primary
                     else SECONDARY if muscle in secondary else OFF)
            parts.append(f'<rect x="{middle + x}" y="{y}" width="{width}" '
                         f'height="{height}" rx="6" fill="{color}"/>')
        parts.append(f'<text x="{middle}" y="260" text-anchor="middle" '
                     f'font-family="sans-serif" font-size="12">{label}</text>')
    return "".join(parts) + "</svg>"
