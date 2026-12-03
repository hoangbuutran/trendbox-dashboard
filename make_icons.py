"""Vẽ icon PWA cho trang thống kê (chạy 1 lần, PNG đã commit): python make_icons.py
Hình: nền xanh gradient, các BOX TrendBox (cam -> xanh) + đường giá đi lên, nến trắng."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent / "icons"
S = 1024                                            # vẽ to rồi thu nhỏ cho mịn


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw(maskable: bool) -> Image.Image:
    im = Image.new("RGBA", (S, S))
    top, bot = (51, 140, 237), (14, 61, 126)          # #338ced -> #0e3d7e
    g = ImageDraw.Draw(im)
    for y in range(S):
        g.line([(0, y), (S, y)], fill=lerp(top, bot, y / S) + (255,))
    if not maskable:                                   # icon thường: bo góc; maskable: tràn nền, hệ điều hành tự cắt
        m = Image.new("L", (S, S), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=255)
        im.putalpha(m)
    d = ImageDraw.Draw(im, "RGBA")
    pad = S * (0.20 if maskable else 0.14)             # maskable: giữ nội dung trong vùng an toàn 80%
    x0, x1, y0, y1 = pad, S - pad, pad * 0.80, S - pad * 1.20         # nhích lên cho cân
    W, H = x1 - x0, y1 - y0
    # 3 box: cam (giảm) -> cam -> xanh (đảo chiều tăng)
    boxes = [(0.00, 0.30, 0.46, 0.74, (244, 114, 48)), (0.33, 0.62, 0.52, 0.82, (244, 114, 48)),
             (0.65, 1.00, 0.10, 0.50, (10, 172, 35))]
    for a, b, c, e, col in boxes:
        d.rounded_rectangle([x0 + W * a, y0 + H * c, x0 + W * b, y0 + H * e], radius=int(S * 0.025),
                            fill=col + (150,), outline=col + (255,), width=int(S * 0.012))
    # nến trắng
    cs = [(0.06, 0.52, 0.66), (0.16, 0.58, 0.72), (0.25, 0.60, 0.70), (0.39, 0.62, 0.76), (0.49, 0.66, 0.78),
          (0.57, 0.60, 0.72), (0.71, 0.40, 0.56), (0.81, 0.26, 0.42), (0.91, 0.14, 0.30)]
    bw = W * 0.055
    for cx, hi, lo in cs:
        x = x0 + W * cx
        d.line([(x, y0 + H * (hi - 0.05)), (x, y0 + H * (lo + 0.05))], fill=(255, 255, 255, 230), width=int(S * 0.010))
        d.rounded_rectangle([x - bw / 2, y0 + H * hi, x + bw / 2, y0 + H * lo], radius=int(S * 0.008), fill=(255, 255, 255, 245))
    # đường flip / xu hướng đi lên
    pts = [(x0 + W * 0.02, y0 + H * 0.70), (x0 + W * 0.30, y0 + H * 0.72), (x0 + W * 0.52, y0 + H * 0.78),
           (x0 + W * 0.66, y0 + H * 0.52), (x0 + W * 0.98, y0 + H * 0.12)]
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).line(pts, fill=(255, 214, 10, 200), width=int(S * 0.05), joint="curve")
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(S * 0.012)))
    d.line(pts, fill=(255, 214, 10, 255), width=int(S * 0.028), joint="curve")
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
