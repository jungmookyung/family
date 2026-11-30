#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""office/icons/icon.svg 와 같은 도안을 Pillow 로 그려 PNG 아이콘을 만든다."""
from PIL import Image, ImageDraw
import os

S = 2048            # 슈퍼샘플 크기
K = S / 512.0       # 좌표 배율 (SVG 512 기준)


def p(pts):
    return [(x * K, y * K) for x, y in pts]


def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def main():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 배경 (둥근 사각형) + 대각 그라디언트
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(112 * K), fill=255)
    grad = Image.new("RGBA", (S, S))
    gd = ImageDraw.Draw(grad)
    c1, c2 = (255, 252, 244), (243, 231, 210)
    for i in range(S):
        t = i / float(S - 1)
        gd.line([(0, i), (S, i)], fill=lerp(c1, c2, t) + (255,))
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)
    # 테두리
    d.rounded_rectangle([14 * K, 14 * K, 498 * K, 498 * K], radius=int(100 * K),
                        outline=(233, 220, 195, 180), width=int(4 * K))

    # 그림자
    d.ellipse([106 * K, 300 * K, 406 * K, 404 * K], fill=(183, 156, 119, 40))

    # 아래층
    d.polygon(p([(256, 246), (386, 311), (256, 376), (126, 311)]), fill=(247, 234, 211))
    d.polygon(p([(126, 311), (256, 376), (256, 400), (126, 335)]), fill=(219, 198, 165))
    d.polygon(p([(386, 311), (256, 376), (256, 400), (386, 335)]), fill=(203, 181, 146))

    # 벽
    d.polygon(p([(256, 180), (386, 245), (386, 311), (256, 246)]), fill=(251, 244, 230))
    d.polygon(p([(256, 180), (126, 245), (126, 311), (256, 246)]), fill=(242, 230, 210))
    # 창
    d.polygon(p([(272, 236), (350, 275), (350, 303), (272, 264)]), fill=(207, 224, 230))
    d.polygon(p([(162, 275), (240, 236), (240, 264), (162, 303)]), fill=(191, 214, 222))

    # 지붕
    roof = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(roof)
    rd.polygon(p([(256, 120), (386, 185), (256, 250), (126, 185)]), fill=(255, 255, 255, 255))
    rmask = roof.split()[3]
    rg = Image.new("RGBA", (S, S))
    rgd = ImageDraw.Draw(rg)
    for i in range(S):
        t = i / float(S - 1)
        rgd.line([(0, i), (S, i)], fill=lerp((246, 231, 204), (235, 215, 182), t) + (255,))
    img.paste(rg, (0, 0), rmask)
    d = ImageDraw.Draw(img)
    d.polygon(p([(256, 120), (386, 185), (386, 199), (256, 264)]), fill=(217, 190, 151))
    d.polygon(p([(256, 120), (126, 185), (126, 199), (256, 264)]), fill=(231, 207, 172))

    # 문
    d.polygon(p([(236, 330), (276, 310), (276, 352), (236, 372)]), fill=(201, 120, 91))
    d.polygon(p([(244, 334), (250, 331), (250, 352), (244, 355)]), fill=(231, 166, 138))

    # 핀
    d.ellipse([310 * K, 150 * K, 390 * K, 230 * K], fill=(201, 120, 91))
    d.polygon(p([(350, 232), (326, 196), (374, 196)]), fill=(201, 120, 91))
    d.ellipse([335 * K, 175 * K, 365 * K, 205 * K], fill=(255, 247, 236))
    # 작은 점
    d.ellipse([138 * K, 100 * K, 178 * K, 140 * K], fill=(143, 169, 138))
    d.ellipse([149 * K, 111 * K, 167 * K, 129 * K], fill=(255, 247, 236))

    out_dir = os.path.dirname(os.path.abspath(__file__))
    for size, name in [(512, "icon-512.png"), (192, "icon-192.png"), (180, "apple-touch-icon.png")]:
        img.resize((size, size), Image.LANCZOS).save(os.path.join(out_dir, name), optimize=True)
        print("wrote", name)


if __name__ == "__main__":
    main()
