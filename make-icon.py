#!/usr/bin/env python3
"""
make-icon.py — Set ikon KabaTask: kartu biru bergradien + grafik dua lapis + Tux.

Butuh Pillow.  Jalankan: python3 make-icon.py
Menghasilkan pkg/icon{16,22,24,32,48,64,128,256,512}.png dan pkg/kabatask.svg
"""

from __future__ import annotations

import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pkg")

CARD_TOP = (8, 94, 188)
CARD_BOT = (26, 130, 226)
AREA_BACK = (54, 116, 188)
AREA_FRONT = (108, 187, 245)
EDGE = (168, 218, 252)
TUX_DARK = (26, 28, 32)
TUX_WHITE = (248, 248, 250)
BEAK = (242, 172, 40)


def make(size: int) -> Image.Image:
    """Render satu ikon pada ukuran tertentu (di-render 4x lalu di-downscale)."""
    S = size * 4
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    margin = int(S * 0.085)
    top = margin + int(S * 0.015)
    bottom = S - margin + int(S * 0.015)
    left, right = margin, S - margin
    radius = int(S * 0.115)
    card = (left, top, right, bottom)

    # ---------------------------------------------------------- kartu (layer)
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for y in range(top, bottom + 1):
        t = (y - top) / max(1, bottom - top)
        col = tuple(int(CARD_TOP[i] + (CARD_BOT[i] - CARD_TOP[i]) * t) for i in range(3))
        d.line((left, y, right, y), fill=col + (255,))

    # ---------------------------------------------------------- grafik
    base = bottom - int(S * 0.015)
    h = base - top

    def wave(points, color, alpha=255):
        pts = [(left + (right - left) * x, base - h * y) for x, y in points]
        poly = pts + [(right, base), (left, base)]
        d.polygon(poly, fill=color + (alpha,))
        return pts

    back = [(0.00, 0.47), (0.07, 0.50), (0.13, 0.36), (0.19, 0.23),
            (0.25, 0.38), (0.33, 0.45), (0.43, 0.43), (0.50, 0.58),
            (0.57, 0.55), (0.65, 0.25), (0.71, 0.19), (0.77, 0.38),
            (0.85, 0.48), (0.93, 0.45), (1.00, 0.48)]
    wave(back, AREA_BACK, 240)

    front = [(0.00, 0.56), (0.07, 0.59), (0.13, 0.44), (0.19, 0.31),
             (0.25, 0.46), (0.33, 0.53), (0.43, 0.51), (0.50, 0.66),
             (0.57, 0.63), (0.65, 0.33), (0.71, 0.27), (0.77, 0.46),
             (0.85, 0.56), (0.93, 0.53), (1.00, 0.56)]
    pts = wave(front, AREA_FRONT, 255)
    d.line(pts, fill=EDGE + (255,), width=max(2, int(S * 0.007)), joint="curve")

    # ---------------------------------------------------------- Tux
    if size >= 32:
        cx = right - S * 0.165
        cy = bottom - S * 0.145
        r = S * 0.105
        # badan + perut
        d.ellipse((cx - r * 0.78, cy - r * 0.60, cx + r * 0.78, cy + r * 1.10),
                  fill=TUX_DARK + (255,))
        d.ellipse((cx - r * 0.55, cy - r * 0.10, cx + r * 0.55, cy + r * 0.98),
                  fill=TUX_WHITE + (255,))
        # kepala
        d.ellipse((cx - r * 0.62, cy - r * 1.42, cx + r * 0.62, cy - r * 0.02),
                  fill=TUX_DARK + (255,))
        # mata
        ew = max(2, int(r * 0.34))
        d.ellipse((cx - r * 0.34, cy - r * 1.02, cx - r * 0.34 + ew, cy - r * 1.02 + ew),
                  fill=(255, 255, 255, 255))
        d.ellipse((cx + r * 0.34 - ew, cy - r * 1.02, cx + r * 0.34, cy - r * 1.02 + ew),
                  fill=(255, 255, 255, 255))
        # paruh
        d.polygon([(cx - r * 0.22, cy - r * 0.66), (cx + r * 0.22, cy - r * 0.66),
                   (cx, cy - r * 0.36)], fill=BEAK + (255,))
        # kaki
        d.ellipse((cx - r * 0.55, cy + r * 0.92, cx - r * 0.02, cy + r * 1.20),
                  fill=BEAK + (255,))
        d.ellipse((cx + r * 0.02, cy + r * 0.92, cx + r * 0.55, cy + r * 1.20),
                  fill=BEAK + (255,))

    # ---------------------------------------------------------- mask sudut bulat
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle(card, radius=radius, fill=255)
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))

    # ---------------------------------------------------------- bayangan
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (left, top + int(S * 0.035), right, bottom + int(S * 0.045)),
        radius=radius, fill=(0, 0, 0, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(S * 0.022))

    canvas = Image.alpha_composite(canvas, shadow)
    canvas = Image.alpha_composite(canvas, layer)
    return canvas.resize((size, size), Image.LANCZOS)


SVG = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <defs>
    <linearGradient id="card" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#085ebc"/>
      <stop offset="100%" stop-color="#1a82e2"/>
    </linearGradient>
    <clipPath id="clip">
      <rect x="22" y="26" width="212" height="212" rx="29"/>
    </clipPath>
  </defs>
  <rect x="22" y="30" width="212" height="212" rx="29" fill="#000" opacity="0.28"/>
  <rect x="22" y="26" width="212" height="212" rx="29" fill="url(#card)"/>
  <g clip-path="url(#clip)">
    <polygon fill="#3674bc" opacity="0.95"
      points="22,175 51,165 70,155 99,151 131,175 159,195 178,179 199,177 234,165 234,238 22,238"/>
    <polygon fill="#6cbbf5"
      points="22,190 48,184 77,180 109,178 137,182 153,166 174,158 199,170 234,181 234,238 22,238"/>
    <polyline fill="none" stroke="#a8dafc" stroke-width="1.6"
      points="22,190 48,184 77,180 109,178 137,182 153,166 174,158 199,170 234,181"/>
  </g>
  <g transform="translate(198 196)">
    <ellipse cx="0" cy="9" rx="17" ry="22" fill="#1a1c20"/>
    <ellipse cx="0" cy="15" rx="12" ry="15" fill="#f8f8fa"/>
    <ellipse cx="0" cy="-13" rx="14" ry="15" fill="#1a1c20"/>
    <circle cx="-5.5" cy="-15" r="2.6" fill="#fff"/>
    <circle cx="5.5" cy="-15" r="2.6" fill="#fff"/>
    <polygon points="-4.5,-8 4.5,-8 0,-2.5" fill="#f2ac28"/>
    <ellipse cx="-6" cy="30" rx="7" ry="3.2" fill="#f2ac28"/>
    <ellipse cx="6" cy="30" rx="7" ry="3.2" fill="#f2ac28"/>
  </g>
</svg>
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    for size in (16, 22, 24, 32, 48, 64, 128, 256, 512):
        path = os.path.join(OUT, f"icon{size}.png")
        make(size).save(path)
        print(f"  icon{size}.png  ({os.path.getsize(path)} B)")
    with open(os.path.join(OUT, "kabatask.svg"), "w") as fh:
        fh.write(SVG)
    print("  kabatask.svg")


if __name__ == "__main__":
    main()
