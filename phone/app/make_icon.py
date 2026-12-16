# Draws the app icon (a fat battery pack, 3 cells, level fill) in the Sailfish launcher sizes.
# Usage: python3 make_icon.py <out dir>  ->  <out dir>/<s>x<s>/toh-chonk.png
import os, sys
from PIL import Image, ImageDraw
out = sys.argv[1]
for s in (86, 108, 128, 172):
    S = s * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, S - 1, S - 1], fill=(45, 30, 70, 255))
    w, h = S * 0.50, S * 0.38
    x0, y0 = S * 0.5 - w / 2 - S * 0.03, S * 0.5 - h / 2
    lw = max(4, int(S * 0.03))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=S * 0.05, outline=(240, 235, 250, 255), width=lw)
    d.rounded_rectangle([x0 + w, S * 0.5 - h * 0.18, x0 + w + S * 0.06, S * 0.5 + h * 0.18], radius=S * 0.015,
                        fill=(240, 235, 250, 255))
    pad = lw * 2
    cw = (w - 2 * pad - 2 * lw) / 3
    for i in range(3):   # three cell blocks, purple like the LED above 75 %
        cx = x0 + pad + i * (cw + lw)
        d.rounded_rectangle([cx, y0 + pad, cx + cw, y0 + h - pad], radius=S * 0.02, fill=(179, 102, 255, 255))
    p = os.path.join(out, f"{s}x{s}")
    os.makedirs(p, exist_ok=True)
    im.resize((s, s), Image.LANCZOS).save(os.path.join(p, "toh-chonk.png"))
print(out)
