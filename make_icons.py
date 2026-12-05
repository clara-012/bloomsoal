"""Membuat favicon & ikon aplikasi (PNG, ICO) dari bentuk vektor sederhana.
Dijalankan sekali: python make_icons.py"""
from PIL import Image, ImageDraw

INK = (27, 42, 73)
BARS = [(91, 125, 177), (62, 142, 154), (47, 143, 107), (181, 139, 42), (192, 102, 46), (138, 79, 158)]
GOLD = (233, 189, 84)
S = 1024  # kanvas super-sampling


def draw_icon(size: int, maskable: bool = False) -> Image.Image:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    radius = 0 if maskable else 232
    d.rounded_rectangle((0, 0, S - 1, S - 1), radius=radius, fill=INK)
    bar_w, gap = 100, 30
    total = 6 * bar_w + 5 * gap
    x0 = (S - total) // 2
    base = 800
    for i, c in enumerate(BARS):
        h = 150 + i * 86
        x = x0 + i * (bar_w + gap)
        d.rounded_rectangle((x, base - h, x + bar_w, base), radius=26, fill=c)
    # kilau empat sudut di atas anak tangga tertinggi
    cx, cy, r = x0 + total - 50, 215, 105
    d.polygon([(cx, cy - r), (cx + r * .28, cy - r * .28), (cx + r, cy),
               (cx + r * .28, cy + r * .28), (cx, cy + r), (cx - r * .28, cy + r * .28),
               (cx - r, cy), (cx - r * .28, cy - r * .28)], fill=GOLD)
    return img.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    draw_icon(512).save("assets/icon-512.png")
    draw_icon(192).save("assets/icon-192.png")
    draw_icon(180, maskable=True).save("assets/apple-touch-icon.png")
    draw_icon(256).save("assets/favicon.png")
    draw_icon(256).save("assets/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("ikon selesai")
