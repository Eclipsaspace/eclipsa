"""Eclipsa logo generator: custom geometric wordmark + eclipse symbol, pure SVG paths (no font needed)."""
import math, os

OUT = os.path.dirname(os.path.abspath(__file__))
SW = 5.5          # wordmark stroke at cap height 100
GAP = 30          # letter spacing

# Letters drawn on a 100-unit cap height; (width, path)
def S_path():
    a = math.radians(30)
    x1, y1 = 30 + 28 * math.cos(a), 25 - 25 * math.sin(a)
    x2, y2 = 30 - 28 * math.cos(a), 75 + 25 * math.sin(a)
    return f"M{x1:.2f} {y1:.2f} A28 25 0 1 0 30 50 A28 25 0 1 1 {x2:.2f} {y2:.2f}"

def C_path():
    a = math.radians(42)
    x, y1, y2 = 50 + 50 * math.cos(a), 50 - 50 * math.sin(a), 50 + 50 * math.sin(a)
    return f"M{x:.2f} {y1:.2f} A50 50 0 1 0 {x:.2f} {y2:.2f}"

LETTERS = [
    (58, "M58 0 H0 V100 H58 M0 50 H50"),            # E
    (100, C_path()),                                 # C
    (55, "M0 0 V100 H55"),                           # L
    (0, "M0 0 V100"),                                # I
    (58, "M0 100 V0 H30 A26 26 0 0 1 30 52 H0"),     # P
    (60, S_path()),                                  # S
    (72, "M0 100 L36 0 L72 100"),                    # Λ (A without crossbar)
]

def wordmark(color, x0=0, y0=0, scale=1.0):
    parts, x = [], 0
    for w, d in LETTERS:
        extra = ' stroke-miterlimit="1"' if d.startswith("M0 100 L36") else ""
        parts.append(f'<path transform="translate({x} 0)" d="{d}"{extra}/>')
        x += w + GAP
    width = x - GAP
    g = (f'<g transform="translate({x0} {y0}) scale({scale})" fill="none" stroke="{color}" '
         f'stroke-width="{SW}" stroke-linejoin="miter" stroke-miterlimit="4" stroke-linecap="butt">' + "".join(parts) + "</g>")
    return g, width

def symbol(color, cx, cy, r):
    """Disc half in sunlight (filled), half in Earth's shadow (outline), dotted orbit + satellite."""
    ro = r * 1.55
    sat = -38                      # satellite angle (deg)
    gap = 9                        # orbit gap around satellite (deg each side)
    sx, sy = cx + ro * math.cos(math.radians(sat)), cy + ro * math.sin(math.radians(sat))
    a0, a1 = math.radians(sat + gap), math.radians(sat - gap + 360)
    ox0, oy0 = cx + ro * math.cos(a0), cy + ro * math.sin(a0)
    ox1, oy1 = cx + ro * math.cos(a1), cy + ro * math.sin(a1)
    sw = r * 0.075
    rf = r + sw / 2
    return (
        f'<g fill="none" stroke="{color}">'
        f'<path d="M{cx} {cy-rf:.2f} A{rf:.2f} {rf:.2f} 0 0 1 {cx} {cy+rf:.2f} Z" fill="{color}" stroke="none"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-width="{sw:.2f}"/>'
        f'<path d="M{ox0:.2f} {oy0:.2f} A{ro:.2f} {ro:.2f} 0 1 1 {ox1:.2f} {oy1:.2f}" stroke-width="{r*0.035:.2f}" '
        f'stroke-dasharray="{r*0.05:.2f} {r*0.16:.2f}" stroke-linecap="round"/>'
        f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="{r*0.09:.2f}" fill="{color}" stroke="none"/>'
        "</g>"
    )

def svg(w, h, body, bg=None):
    rect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f"{rect}{body}</svg>\n")

def save(name, content):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(content)

_, WM = wordmark("#000")
for tone, col in (("white", "#F2F2F2"), ("black", "#0A0A0A")):
    # symbol only
    save(f"eclipsa-symbol-{tone}.svg", svg(200, 200, symbol(col, 100, 100, 58)))
    # wordmark only
    g, _ = wordmark(col, 10, 10)
    save(f"eclipsa-wordmark-{tone}.svg", svg(int(WM + 20), 120, g))
    # stacked: symbol above wordmark
    s = 0.5
    g, _ = wordmark(col, (700 - WM * s) / 2, 330, s)
    save(f"eclipsa-stacked-{tone}.svg", svg(700, 420, symbol(col, 350, 160, 80) + g))
    # horizontal: symbol left, wordmark right
    s = 0.6
    g, _ = wordmark(col, 230, 70, s)
    save(f"eclipsa-horizontal-{tone}.svg", svg(int(230 + WM * s + 30), 200, symbol(col, 100, 100, 52) + g))

# social: profile picture + X banner (black background, dark-only brand)
save("eclipsa-profile.svg", svg(1000, 1000, symbol("#F2F2F2", 500, 500, 230), bg="#000"))
s = 1.1
g, _ = wordmark("#F2F2F2", (1500 - WM * s) / 2, 195, s)
save("eclipsa-x-banner.svg", svg(1500, 500, g, bg="#000"))
print("ok", round(WM))
