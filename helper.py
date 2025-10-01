def hsl(h: float, s: float, l: float) -> tuple[int, int, int]:
    """
    Convert CSS HSL to RGB.

    h: Hue in degrees [0–360)
    s: Saturation in percent [0–100]
    l: Lightness in percent [0–100]

    Returns: (R, G, B) each in [0–255], rounded to nearest integer.
    """
    h = h % 360 / 360
    s = max(0, min(s, 100)) / 100
    l = max(0, min(l, 100)) / 100

    def hue_to_rgb(p: float, q: float, t: float) -> float:
        if t < 0: t += 1
        if t > 1: t -= 1
        if t < 1 / 6: return p + (q - p) * 6 * t
        if t < 1 / 2: return q
        if t < 2 / 3: return p + (q - p) * (2 / 3 - t) * 6
        return p

    if s == 0:
        r = g = b = l
    else:
        q = l * (1 + s) if l < 0.5 else l + s - l * s
        p = 2 * l - q
        r = hue_to_rgb(p, q, h + 1 / 3)
        g = hue_to_rgb(p, q, h)
        b = hue_to_rgb(p, q, h - 1 / 3)

    return (round(r * 255), round(g * 255), round(b * 255))

def hex(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))