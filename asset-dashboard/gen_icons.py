#!/usr/bin/env python3
"""내 자산 대시보드 앱 아이콘 생성 (192 / 512 / maskable-512).

다크 네이비 배경 위에 상승하는 막대 3개 — '자산 차트'를 작은 크기에서도 또렷하게 보여준다.
4배 해상도로 그린 뒤 LANCZOS 로 줄여 가장자리를 매끄럽게 만든다.
"""
from PIL import Image, ImageDraw, ImageFilter

S = 1024
SCALE = 4                       # 슈퍼샘플링

NAVY_TOP = (13, 20, 38)         # #0d1426
NAVY_BOTTOM = (28, 39, 58)      # #1c273a
BAR_COLORS = [(37, 99, 235), (56, 130, 246), (16, 185, 129)]  # blue, light blue, emerald


def gradient(size):
    img = Image.new("RGB", (size, size), NAVY_TOP)
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / (size - 1)
        c = tuple(round(NAVY_TOP[i] + (NAVY_BOTTOM[i] - NAVY_TOP[i]) * t) for i in range(3))
        d.line([(0, y), (size, y)], fill=c)
    return img


def lighten(c, amt):
    return tuple(round(c[i] + (255 - c[i]) * amt) for i in range(3))


def draw_icon(maskable=False):
    size = 256 * SCALE
    u = size / 1024.0
    sh = lambda v: int(round(v * u))

    base = gradient(size).convert("RGBA")

    if not maskable:
        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=sh(226), fill=255)
        base.putalpha(mask)
    else:
        base.putalpha(Image.new("L", (size, size), 255))

    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # 은은한 카드 패널
    d.rounded_rectangle([sh(150), sh(272), sh(874), sh(816)], radius=sh(88), fill=(255, 255, 255, 12))

    # 막대 뒤 소프트 글로우
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([sh(280), sh(300), sh(780), sh(720)], fill=(59, 130, 246, 32))
    glow = glow.filter(ImageFilter.GaussianBlur(sh(95)))
    layer = Image.alpha_composite(layer, glow)
    d = ImageDraw.Draw(layer)

    # 기준선
    d.rounded_rectangle([sh(238), sh(756), sh(786), sh(770)], radius=sh(7), fill=(255, 255, 255, 52))

    # 막대 3개 (오름차순) — 위는 밝고 아래로 짙어지는 세로 그라데이션, 둥근 모서리
    bars = [(252, 556), (444, 444), (636, 336)]   # x0, y_top
    bw, bottom, radius = 136, 756, 32
    for (x0, y_top), color in zip(bars, BAR_COLORS):
        h = bottom - y_top
        bimg = Image.new("RGBA", (sh(bw), sh(h)), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bimg)
        top_c = lighten(color, 0.26)
        for yy in range(sh(h)):
            t = yy / max(1, sh(h) - 1)
            c = tuple(round(top_c[i] + (color[i] - top_c[i]) * t) for i in range(3))
            bd.line([(0, yy), (sh(bw), yy)], fill=c + (255,))
        bmask = Image.new("L", bimg.size, 0)
        ImageDraw.Draw(bmask).rounded_rectangle([0, 0, bimg.width - 1, bimg.height - 1],
                                                radius=sh(radius), fill=255)
        layer.paste(bimg, (sh(x0), sh(y_top)), bmask)

    return Image.alpha_composite(base, layer)


def main():
    rounded = draw_icon(maskable=False)
    for px in (192, 512):
        rounded.resize((px, px), Image.LANCZOS).save(f"icons/icon-{px}.png", optimize=True)

    full = draw_icon(maskable=True)
    inner = full.resize((int(S * 0.84), int(S * 0.84)), Image.LANCZOS)
    canvas = gradient(S).convert("RGBA")
    off = (S - inner.width) // 2
    canvas.alpha_composite(inner, (off, off))
    canvas.resize((512, 512), Image.LANCZOS).save("icons/icon-maskable-512.png", optimize=True)
    print("icons written")


if __name__ == "__main__":
    main()
