"""Vẽ icon PWA cho trang thống kê (chạy 1 lần, PNG đã commit): python make_icons.py
Hình (11/12/2026): nền tối, 3 box TrendBox bậc thang (cam -> cam -> xanh = đảo chiều tăng) + mũi tên trắng đi lên. Gọn, rõ ở cỡ nhỏ."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent / "icons"
S = 1024                                            # vẽ to rồi thu nhỏ cho mịn
ORANGE, GREEN, WHITE = (255, 138, 61), (34, 197, 94), (255, 255, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw(maskable: bool) -> Image.Image:
    im = Image.new("RGBA", (S, S))
    g = ImageDraw.Draw(im)
    top, bot = (30, 36, 52), (10, 12, 18)            # nền xám xanh đậm -> gần đen (khớp theme #0b0b0b)
    for y in range(S):
        g.line([(0, y), (S, y)], fill=lerp(top, bot, y / S) + (255,))
    if not maskable:                                   # icon thường: bo góc; maskable: tràn nền, hệ điều hành tự cắt
        m = Image.new("L", (S, S), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.23), fill=255)
        im.putalpha(m)
    pad = S * (0.22 if maskable else 0.15)             # maskable: nội dung trong vùng an toàn
    x0, x1, y0, y1 = pad, S - pad, pad, S - pad
    W, H = x1 - x0, y1 - y0
    gap = W * 0.06
    bw = (W - 2 * gap) / 3
    # 3 box bậc thang: (đáy, đỉnh) theo tỉ lệ chiều cao, từ dưới lên
    boxes = [(0.62, 1.00, ORANGE), (0.44, 0.80, ORANGE), (0.00, 0.56, GREEN)]
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    rects = []
    for i, (t, b, col) in enumerate(boxes):
        r = [x0 + i * (bw + gap), y0 + H * t, x0 + i * (bw + gap) + bw, y0 + H * b]
        rects.append((r, col))
        gd.rounded_rectangle(r, radius=int(S * 0.05), fill=col + (90 if col == GREEN else 40,))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(S * 0.04)))
    d = ImageDraw.Draw(im, "RGBA")
    for r, col in rects:
        d.rounded_rectangle(r, radius=int(S * 0.05), fill=col + (255,))
    # mũi tên trắng: từ giữa box 1 -> đỉnh box 3
    (r1, _), (r2, _), (r3, _) = rects
    pts = [((r1[0] + r1[2]) / 2, (r1[1] + r1[3]) / 2 + H * 0.04), ((r2[0] + r2[2]) / 2, (r2[1] + r2[3]) / 2 + H * 0.02),
           (r3[0] + bw * 0.62, r3[1] + H * 0.20)]
    lw = int(S * 0.05)
    import math
    (ax, ay), (bx, by) = pts[1], pts[2]
    ang = math.atan2(by - ay, bx - ax)
    L, Wd = S * 0.15, S * 0.095
    tip = (bx + math.cos(ang) * L * 0.5, by + math.sin(ang) * L * 0.5)
    base = (tip[0] - math.cos(ang) * L, tip[1] - math.sin(ang) * L)
    nx, ny = -math.sin(ang), math.cos(ang)
    tri = [tip, (base[0] + nx * Wd, base[1] + ny * Wd), (base[0] - nx * Wd, base[1] - ny * Wd)]
    line = pts[:2] + [base]
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))                      # bóng tối mờ sau mũi tên cho nổi trên box
    sd = ImageDraw.Draw(sh)
    sd.line(line, fill=(0, 0, 0, 170), width=int(lw * 1.8), joint="curve"); sd.polygon(tri, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S * 0.018)))
    d = ImageDraw.Draw(im, "RGBA")
    d.line(line, fill=WHITE + (255,), width=lw, joint="curve")
    p = pts[0]
    d.ellipse([p[0] - lw / 2, p[1] - lw / 2, p[0] + lw / 2, p[1] + lw / 2], fill=WHITE + (255,))
    d.polygon(tri, fill=WHITE + (255,))
    return im


def main():
    OUT.mkdir(exist_ok=True)
    std, msk = draw(False), draw(True)
    for n in (512, 192, 96, 48, 32):
        std.resize((n, n), Image.LANCZOS).save(OUT / f"icon-{n}.png", optimize=True)
    for n in (512, 192):
        msk.resize((n, n), Image.LANCZOS).save(OUT / f"maskable-{n}.png", optimize=True)
    msk.convert("RGB").resize((180, 180), Image.LANCZOS).save(OUT / "apple-touch-icon.png", optimize=True)   # iOS tự bo góc
    print("xong", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
