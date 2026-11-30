#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""정무경의 가상 사무실 — 아이소메트릭 디오라마 SVG 생성기 (v2)

로컬 좌표: 방 중심 기준 (u, v) 평면, u/v ∈ [-0.5, 0.5] 가 방 한 칸.
  화면 x = cx + (u - v) * A
  화면 y = cy + (u + v) * B        (A = 132, B = 66)
높이는 화면 y 에서 그대로 뺀다 (h = 픽셀).
"""

import json
import os
import sys

A = 132.0
B = 66.0

S = 1.40            # 장면 확대 배율
TX = -248.0
TY = -90.0

# ── 팔레트 ───────────────────────────────────────────────────────────
OUT = "#BC9B6C"
OUT_W = 2.6

WALL = "#FBF1DD"
WALL_R = "#F1DFC1"
WALL_TOP = "#D8BE94"
WALL_BASE = "#E7D6B6"

FLOOR = "#EAD3AC"
FLOOR_A = "#E9D5B2"
SLAB = "#D0B68A"
SLAB_D = "#B99C6C"

WOOD = "#DCBB8C"
WOOD_R = "#BE9A67"
WOOD_L = "#A48053"
OAK = "#E7D1AB"
OAK_R = "#CFB489"
OAK_L = "#B3986C"

WHITE = "#FFFDF7"
PAPER = "#FFFCF3"
DARK = "#5C6B70"
DARK_R = "#4A575C"
DARK_L = "#3D484D"

TERRA = "#D98E6F"
TERRA_R = "#C4765A"
TERRA_L = "#B0664C"
SAGE = "#A7C09E"
SAGE_R = "#8DAA86"
SAGE_L = "#7C9A76"
MUST = "#EDCB74"
SKY = "#A9C7DB"
PINK = "#E6AEAD"
INK = "#4A3D30"

# ── 그리기 도우미 ─────────────────────────────────────────────────────
def q(cx, cy, u, v, h=0.0):
    return (cx + (u - v) * A, cy + (u + v) * B - h)

def poly(pts, fill, op=None, stroke=OUT, sw=OUT_W):
    s = " ".join("%.1f,%.1f" % (x, y) for x, y in pts)
    a = ' opacity="%s"' % op if op is not None else ""
    st = ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (stroke, sw) if stroke else ""
    return '<polygon points="%s" fill="%s"%s%s/>' % (s, fill, a, st)

def el(cx, cy, rx, ry, fill, op=None, stroke=None, sw=0, transform=None):
    a = ' opacity="%s"' % op if op is not None else ""
    st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ""
    t = ' transform="%s"' % transform if transform else ""
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"%s%s%s/>' % (cx, cy, rx, ry, fill, a, st, t)

def box(cx, cy, u0, v0, du, dv, h, top, right, left, stroke=OUT):
    """(u0,v0) 에서 (du,dv) 크기, 높이 h 픽셀의 육면체."""
    C1 = q(cx, cy, u0, v0)
    C2 = q(cx, cy, u0 + du, v0)
    C3 = q(cx, cy, u0 + du, v0 + dv)
    C4 = q(cx, cy, u0, v0 + dv)
    def up(p):
        return (p[0], p[1] - h)
    return (poly([C2, C3, up(C3), up(C2)], right, stroke=stroke) +
            poly([C3, C4, up(C4), up(C3)], left, stroke=stroke) +
            poly([up(C1), up(C2), up(C3), up(C4)], top, stroke=stroke))

def cyl(cx, cy, u, v, r, h, side, top, ry=None, stroke=OUT, op=None):
    ry = r * 0.5 if ry is None else ry
    x, y = q(cx, cy, u, v)
    side_path = ('<path d="M %.1f %.1f L %.1f %.1f A %.1f %.1f 0 0 0 %.1f %.1f L %.1f %.1f Z" fill="%s"%s%s/>'
                 % (x - r, y, x - r, y - h, r, ry, x + r, y - h, x + r, y, side,
                    ' opacity="%s"' % op if op else "",
                    ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (stroke, OUT_W) if stroke else ""))
    return side_path + el(x, y - h, r, ry, top, op=op, stroke=stroke, sw=OUT_W if stroke else 0)

def sh(cx, cy, u, v, rx, ry, op="0.13"):
    x, y = q(cx, cy, u, v)
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#8B7355" opacity="%s" filter="url(#softblur)"/>' % (x, y, rx, ry, op)

def plant(cx, cy, u, v, s=1.0):
    r, h = 11 * s, 14 * s
    out = [sh(cx, cy, u + 0.02, v + 0.03, r * 1.6, r * 0.9, "0.10")]
    out.append(cyl(cx, cy, u, v, r, h, TERRA_R, TERRA))
    x, y = q(cx, cy, u, v)
    y0 = y - h
    for dx, dy, rx, ry, ang in [(-8, -8, 11 * s, 5 * s, -42), (8, -9, 11 * s, 5 * s, 42),
                                (-3, -17, 10 * s, 4.6 * s, -18), (4, -19, 9 * s, 4.2 * s, 20),
                                (0, -26, 7 * s, 3.6 * s, 0)]:
        out.append(el(x + dx * s, y0 + dy * s, rx, ry, SAGE if ang > 0 else SAGE_R,
                      stroke=SAGE_L, sw=1.6,
                      transform="rotate(%s %.1f %.1f)" % (ang, x + dx * s, y0 + dy * s)))
    return "".join(out)

def lamp(cx, cy, u, v, top_y, drop=18):
    x = cx + (u - v) * A
    y1 = top_y
    y2 = top_y + drop
    return ('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#C4AE8B" stroke-width="1.8"/>' % (x, y1, x, y2) +
            poly([(x - 12, y2 + 11), (x + 12, y2 + 11), (x, y2)], MUST, stroke="#C9A454") +
            el(x, y2 + 12, 4.5, 2.2, "#FFF2C8"))

def rug(cx, cy, u, v, rx, ry, fill, edge="#FFFFFF"):
    x, y = q(cx, cy, u, v)
    return (el(x, y, rx, ry, fill, stroke=None) +
            el(x, y, rx * 0.78, ry * 0.78, "none", stroke=edge, sw=2.4) +
            el(x, y, rx * 0.5, ry * 0.5, "none", stroke=edge, sw=1.6))

def paper(cx, cy, u, v, w=14, h=9, rot=0):
    x, y = q(cx, cy, u, v)
    return ('<g transform="rotate(%s %.1f %.1f)"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.5" fill="%s" stroke="%s" stroke-width="1.2"/>'
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#E6DCC8" stroke-width="1.2"/>'
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#E6DCC8" stroke-width="1.2"/></g>'
            % (rot, x, y, x - w / 2, y - h / 2, w, h, PAPER, OUT,
               x - w / 2 + 2, y - 1, x + w / 2 - 2, y - 1,
               x - w / 2 + 2, y + 2.5, x + w / 2 - 5, y + 2.5))

def mug(cx, cy, u, v, h=0, col=TERRA):
    x, y = q(cx, cy, u, v, h)
    return (el(x, y, 4.6, 2.4, col, stroke=TERRA_L, sw=1.4) +
            poly([(x - 4.6, y), (x - 4.6, y - 6), (x + 4.6, y - 6), (x + 4.6, y)], col, stroke=TERRA_L) +
            el(x, y - 6, 4.6, 2.4, WHITE, stroke=TERRA_L, sw=1.4) +
            '<path d="M %.1f %.1f q 4 -1 0 -5" fill="none" stroke="%s" stroke-width="1.6"/>' % (x + 4.6, y - 3.5, TERRA_L))

def monitor(cx, cy, u, v, base_h, w=0.20, panel=DARK, chart=True):
    """base_h 높이의 면 위에 놓인 모니터."""
    x, y = q(cx, cy, u, v, base_h)
    pw = w * A * 1.15
    ph = pw * 0.66
    out = []
    # 받침
    out.append(poly([(x - 7, y), (x + 7, y - 3), (x + 7, y - 8), (x - 7, y - 5)], "#BDB3A2", stroke=OUT))
    # 패널
    out.append(poly([(x - pw / 2, y - 8), (x + pw / 2, y - 14), (x + pw / 2, y - 14 - ph), (x - pw / 2, y - 8 - ph)], panel, stroke="#3F4A4F"))
    ix0 = x - pw / 2 + 3.5
    out.append(poly([(ix0, y - 11), (x + pw / 2 - 3.5, y - 16), (x + pw / 2 - 3.5, y - 11 - ph),
                     (ix0, y - 6 - ph)], "#EAF3F2", stroke=None))
    if chart:
        for i, (fx, fh, col) in enumerate([(0.16, 0.34, SKY), (0.42, 0.58, SAGE), (0.68, 0.86, TERRA)]):
            bx = ix0 + 2 + fx * (pw - 16)
            bw = 5.0
            bh = fh * (ph - 12)
            by = y - 10 + 0
            out.append(poly([(bx, by), (bx + bw, by - 1.4), (bx + bw, by - 1.4 - bh), (bx, by - bh)], col, stroke=None))
    return "".join(out)

def chair(cx, cy, u, v, col=TERRA, col_r=TERRA_R, col_l=TERRA_L, h=16):
    out = [sh(cx, cy, u + 0.02, v + 0.03, 20, 10, "0.10")]
    out.append(box(cx, cy, u - 0.062, v - 0.062, 0.124, 0.124, h, col, col_r, col_l))
    # 등받이 (앞쪽이 아니라 뒤쪽 = u,v 작은 쪽)
    out.append(box(cx, cy, u - 0.062, v - 0.092, 0.124, 0.028, h + 8, col, col_r, col_l))
    return "".join(out)

def shelf(cx, cy, u, v, du=0.14, dv=0.34, h=58, vertical=True):
    """벽을 따라 놓인 책장. vertical=True 면 v 방향으로 길다."""
    out = [box(cx, cy, u, v, du if vertical else dv, dv if vertical else du, h, OAK, OAK_R, OAK_L)]
    cols = [TERRA, SAGE, MUST, SKY, PINK, SAGE_R, TERRA_R]
    x0, y0 = q(cx, cy, u + du * 0.5, v + dv * 0.5, 0)
    for row in range(3):
        by = y0 - 10 - row * 17
        for i in range(4):
            bx = x0 - 22 + i * 11
            out.append(poly([(bx, by), (bx + 8, by - 1.3), (bx + 8, by - 13), (bx, by - 12)], cols[(i + row * 2) % len(cols)], stroke=None))
    return "".join(out)

def frames(cx, cy, u, v, n=2, h=22):
    """뒤쪽 벽에 걸린 액자들 (u 고정, v 변화)."""
    out = []
    for i in range(n):
        vv = v + i * 0.26
        p0 = q(cx, cy, u, vv, h)
        p1 = q(cx, cy, u, vv + 0.20, h)
        p2 = q(cx, cy, u, vv + 0.20, h + 30)
        p3 = q(cx, cy, u, vv, h + 30)
        out.append(poly([p0, p1, p2, p3], WHITE, stroke=OUT))
        q0 = q(cx, cy, u, vv + 0.03, h + 4)
        q1 = q(cx, cy, u, vv + 0.17, h + 4)
        q2 = q(cx, cy, u, vv + 0.17, h + 26)
        q3 = q(cx, cy, u, vv + 0.03, h + 26)
        out.append(poly([q0, q1, q2, q3], "#F2E8D5" if i % 2 == 0 else "#E8E3DA", stroke=None))
    return "".join(out)

# ── 방 구조 ──────────────────────────────────────────────────────────
def room_open(cx, cy, floor=FLOOR, inset=10.0, slab=12.0):
    Ai = A - inset
    Bi = (B - inset * 0.5)
    top = (cx, cy - Bi)
    right = (cx + Ai, cy)
    bot = (cx, cy + Bi)
    left = (cx - Ai, cy)
    out = ['<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#A08862" opacity="0.16" filter="url(#bigblur)"/>'
           % (cx + 8, cy + B * 0.86, A * 1.0, B * 0.72)]
    out.append(poly([left, bot, (bot[0], bot[1] + slab), (left[0], left[1] + slab)], SLAB))
    out.append(poly([bot, right, (right[0], right[1] + slab), (bot[0], bot[1] + slab)], SLAB_D))
    out.append(poly([top, right, bot, left], floor))
    # 나뭇결
    for i in range(1, 6):
        t = i / 6.0
        a = (top[0] + (left[0] - top[0]) * t, top[1] + (left[1] - top[1]) * t)
        b = (right[0] + (bot[0] - right[0]) * t, right[1] + (bot[1] - right[1]) * t)
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#C7A472" stroke-width="1.3" opacity="0.30" stroke-linecap="round"/>'
                   % (a[0], a[1], b[0], b[1]))
    # 바닥 결 (은은한 안쪽 테두리)
    inn = 12
    out.append(poly([(top[0], top[1] + inn * 0.5), (right[0] - inn, right[1]),
                     (bot[0], bot[1] - inn * 0.5), (left[0] + inn, left[1])], "none", stroke="#FFFFFF", sw=2.0))
    return "".join(out), (top, right, bot, left)

def room_walls(cx, cy, H, top, right, left):
    out = []
    out.append(poly([(top[0], top[1]), (right[0], right[1]),
                     (right[0], right[1] - H), (top[0], top[1] - H)], WALL_R))
    out.append(poly([(top[0], top[1]), (left[0], left[1]),
                     (left[0], left[1] - H), (top[0], top[1] - H)], WALL))
    # 상단 마감 테
    out.append(poly([(top[0], top[1] - H), (right[0], right[1] - H),
                     (right[0], right[1] - H - 6), (top[0], top[1] - H - 6)], WALL_TOP))
    out.append(poly([(top[0], top[1] - H), (left[0], left[1] - H),
                     (left[0], left[1] - H - 6), (top[0], top[1] - H - 6)], "#EFE2CB"))
    # 걸레받이
    out.append(poly([(top[0], top[1] - 7), (right[0], right[1] - 7), (right[0], right[1]), (top[0], top[1])], WALL_BASE, stroke=None))
    out.append(poly([(top[0], top[1] - 7), (left[0], left[1] - 7), (left[0], left[1]), (top[0], top[1])], "#F3E9D7", stroke=None))
    return "".join(out)

# ── 방별 구성 ────────────────────────────────────────────────────────
def room_ceo(cx, cy):
    H = 74
    base, (top, right, bot, left) = room_open(cx, cy, "#EFD3AE")
    s = [base, room_walls(cx, cy, H, top, right, left)]
    s.append(rug(cx, cy, -0.02, 0.12, 74, 38, "#F4E4D2"))

    # 책상
    s.append(sh(cx, cy, 0.0, -0.10, 78, 34, "0.13"))
    s.append(box(cx, cy, -0.26, -0.30, 0.52, 0.24, 24, WOOD, WOOD_R, WOOD_L))
    s.append(box(cx, cy, -0.26, -0.30, 0.02, 0.24, 16, WOOD_R, WOOD_L, WOOD_L))  # 옆판
    # 노트북
    x, y = q(cx, cy, -0.12, -0.24, 24)
    s.append(poly([(x - 15, y), (x + 9, y - 2.5), (x + 9, y - 5), (x - 15, y - 2.5)], "#EDE9E0", stroke=OUT))
    s.append(poly([(x - 15, y), (x + 9, y - 2.5), (x + 9, y - 20), (x - 15, y - 17.5)], "#B7C6CE", stroke="#93A7B2"))
    s.append(poly([(x - 13, y - 2), (x + 7, y - 4), (x + 7, y - 17.5), (x - 13, y - 15.5)], "#DCEBF0", stroke=None))
    # 트로피
    x, y = q(cx, cy, 0.14, -0.22, 24)
    s.append(poly([(x - 9, y), (x + 9, y - 2), (x + 9, y - 5), (x - 9, y - 3)], "#C9A94E", stroke="#A98A35"))
    s.append('<path d="M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f L %.1f %.1f Z" fill="%s" stroke="#B08E3C" stroke-width="1.6"/>'
             % (x - 8, y - 5, x - 9, y - 18, x + 7, y - 20, x + 7, y - 7, x - 7, y - 5, MUST))
    s.append(mug(cx, cy, 0.30, -0.16, 24, TERRA))
    s.append(paper(cx, cy, -0.05, -0.13, 16, 10, -6))
    # 의자
    s.append(chair(cx, cy, -0.02, 0.09, "#8E7C68", "#7A6957", "#6C5C4C", 17))
    # 책장 (오른쪽 벽)
    s.append(shelf(cx, cy, 0.30, -0.44, du=0.14, dv=0.36, h=54))
    # 액자 (왼쪽 벽)
    s.append(frames(cx, cy, -0.42, -0.14, 1, h=16))
    s.append(plant(cx, cy, -0.38, -0.16, 1.0))
    s.append(lamp(cx, cy, -0.02, -0.02, q(cx, cy, 0, 0, H)[1] + 6, 20))
    return "".join(s)

def room_ai(cx, cy):
    global A, B
    oA, oB = A, B
    A, B = 96.0, 48.0
    H = 56
    base, (top, right, bot, left) = room_open(cx, cy, "#F2EADA")
    s = [base, room_walls(cx, cy, H, top, right, left)]
    # 서버 랙
    s.append(box(cx, cy, -0.36, -0.34, 0.18, 0.15, 46, DARK, DARK_R, DARK_L))
    x, y = q(cx, cy, -0.18, -0.19, 38)
    for i in range(3):
        s.append(poly([(x - 8, y - i * 10), (x + 2, y - i * 10 - 2), (x + 2, y - i * 10 - 6), (x - 8, y - i * 10 - 4)], "#8FD3B6", stroke=None))
    # 책상 + 모니터
    s.append(box(cx, cy, 0.00, -0.34, 0.24, 0.16, 12, OAK, OAK_R, OAK_L))
    x, y = q(cx, cy, 0.12, -0.26, 12)
    s.append(poly([(x - 13, y), (x + 7, y - 3), (x + 7, y - 22), (x - 13, y - 19)], DARK, stroke=DARK_L))
    s.append(poly([(x - 11, y - 2), (x + 5, y - 4), (x + 5, y - 19), (x - 11, y - 17)], "#9FE0EA", stroke=None))
    # 로봇
    x, y = q(cx, cy, 0.04, 0.14)
    s.append(sh(cx, cy, 0.06, 0.18, 18, 9, "0.12"))
    s.append(poly([(x - 11, y - 16), (x + 9, y - 20), (x + 10, y - 6), (x - 10, y - 2)], WHITE, stroke=OUT))
    s.append(el(x - 1, y - 26, 14, 13, WHITE, stroke=OUT))
    s.append(el(x - 5, y - 26, 2.6, 3.0, "#4B5A62", stroke=None))
    s.append(el(x + 4, y - 28, 2.6, 3.0, "#4B5A62", stroke=None))
    s.append('<path d="M %.1f %.1f q 4 3 8 0" fill="none" stroke="%s" stroke-width="1.4"/>' % (x - 3, y - 22, "#8CA0A8"))
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#B8B2A4" stroke-width="1.8"/>' % (x - 1, y - 38, x - 1, y - 44))
    s.append(el(x - 1, y - 45, 3, 3, TERRA, stroke=TERRA_L, sw=1.2))
    s.append(plant(cx, cy, 0.34, -0.24, 0.62))
    A, B = oA, oB
    return "".join(s)

def room_finance(cx, cy):
    H = 64
    base, (top, right, bot, left) = room_open(cx, cy, "#DCE2CC")
    s = [base, room_walls(cx, cy, H, top, right, left)]
    s.append(rug(cx, cy, 0.0, 0.14, 70, 36, "#E6EBE0"))
    # 책상
    s.append(sh(cx, cy, -0.04, -0.10, 74, 32, "0.13"))
    s.append(box(cx, cy, -0.30, -0.30, 0.50, 0.22, 23, WOOD, WOOD_R, WOOD_L))
    # 모니터 (책상 위)
    s.append(monitor(cx, cy, -0.12, -0.20, 23, w=0.20))
    # 계산기
    x, y = q(cx, cy, 0.10, -0.18, 23)
    s.append(poly([(x - 9, y), (x + 7, y - 2), (x + 7, y - 8), (x - 9, y - 6)], "#7C878D", stroke="#5F6A6F"))
    for r in range(2):
        for c in range(3):
            s.append(el(x - 5 + c * 5, y - 3 + r * 2.4, 1.3, 1.0, "#D5E0E3", stroke=None))
    # 저금통
    x, y = q(cx, cy, -0.30, -0.10, 23)
    s.append(el(x, y - 8, 12, 8, PINK, stroke="#C98B8A", sw=1.6))
    s.append('<rect x="%.1f" y="%.1f" width="7" height="2.2" rx="1" fill="#B97F7E"/>' % (x - 3.5, y - 17))
    s.append(el(x + 10, y - 10, 4, 3, "#F0C9C8", stroke="#C98B8A", sw=1.2))
    # 금고
    s.append(box(cx, cy, 0.28, -0.34, 0.16, 0.16, 36, "#9DB3AA", "#88A096", "#75897F"))
    x, y = q(cx, cy, 0.44, -0.26, 20)
    s.append(el(x, y, 4, 4, "#DCE8E2", stroke="#6F857B", sw=1.2))
    # 서류 캐비닛
    s.append(box(cx, cy, 0.10, -0.44, 0.16, 0.12, 48, "#E8DCC6", "#D3C3A6", "#BFAE8D"))
    s.append(chair(cx, cy, -0.04, 0.06, SAGE, SAGE_R, SAGE_L, 16))
    s.append(plant(cx, cy, -0.38, -0.14, 0.9))
    s.append(lamp(cx, cy, 0.0, -0.02, q(cx, cy, 0, 0, H)[1] + 6, 18))
    return "".join(s)

def room_pantry(cx, cy):
    H = 64
    base, (top, right, bot, left) = room_open(cx, cy, "#F4DAB4")
    s = [base, room_walls(cx, cy, H, top, right, left)]
    s.append(rug(cx, cy, 0.0, 0.16, 72, 36, "#F4E3D6"))
    # 카운터 (왼쪽 벽)
    s.append(box(cx, cy, -0.42, -0.34, 0.42, 0.20, 30, WHITE, "#EDE3D0", "#DACDB8"))
    # 커피머신
    s.append(box(cx, cy, -0.38, -0.30, 0.14, 0.10, 24, "#EFEDE6", "#D9D5CA", "#C3BFB4"))
    x, y = q(cx, cy, -0.24, -0.24, 30)
    s.append(poly([(x - 6, y), (x + 6, y - 2), (x + 6, y - 10), (x - 6, y - 8)], "#5F5A52", stroke=None))
    s.append(el(x - 1, y - 4, 3.5, 1.8, TERRA, stroke=None))
    s.append(mug(cx, cy, -0.16, -0.24, 30, WHITE))
    s.append(mug(cx, cy, -0.06, -0.22, 30, TERRA))
    # 냉장고
    s.append(box(cx, cy, 0.26, -0.38, 0.16, 0.14, 52, "#F4F2EC", "#E0DED5", "#CAC8BE"))
    x, y = q(cx, cy, 0.42, -0.31, 34)
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#B9B6AC" stroke-width="2"/>' % (x + 2, y + 6, x + 2, y + 22))
    # 둥근 테이블
    x, y = q(cx, cy, -0.04, 0.12)
    s.append(sh(cx, cy, -0.04, 0.18, 30, 15, "0.12"))
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#C2A176" stroke-width="4"/>' % (x, y - 2, x, y + 5))
    s.append(cyl(cx, cy, -0.04, 0.12, 27, 22, "#D9C09A", OAK, ry=13))
    s.append(mug(cx, cy, 0.04, 0.10, 22, TERRA))
    s.append(paper(cx, cy, -0.12, 0.10, 10, 7, 12))
    # 스툴
    for (uu, vv) in [(-0.26, 0.02), (0.14, 0.02)]:
        s.append(cyl(cx, cy, uu, vv, 10, 16, "#CDB995", "#E7D7BA", ry=5))
    s.append(plant(cx, cy, -0.38, 0.02, 0.95))
    s.append(lamp(cx, cy, -0.04, 0.06, q(cx, cy, 0, 0, H)[1] + 6, 18))
    return "".join(s)

def room_studio(cx, cy):
    H = 64
    base, (top, right, bot, left) = room_open(cx, cy, "#E6DCEB")
    s = [base, room_walls(cx, cy, H, top, right, left)]
    s.append(rug(cx, cy, 0.0, 0.16, 70, 35, "#EAE3EA"))
    # 이젤 + 촬영 화면
    x, y = q(cx, cy, 0.18, -0.18)
    s.append(sh(cx, cy, 0.18, -0.14, 34, 17, "0.12"))
    s.append('<path d="M %.1f %.1f L %.1f %.1f M %.1f %.1f L %.1f %.1f M %.1f %.1f L %.1f %.1f" fill="none" stroke="%s" stroke-width="3.4" stroke-linecap="round"/>'
             % (x - 22, y, x - 12, y - 58, x + 22, y, x + 12, y - 58, x - 2, y + 3, x - 2, y - 58, WOOD_L))
    s.append(poly([(x - 30, y - 56), (x + 26, y - 62), (x + 26, y - 104), (x - 30, y - 98)], DARK, stroke=DARK_L))
    s.append(poly([(x - 27, y - 59), (x + 23, y - 64.5), (x + 23, y - 100.5), (x - 27, y - 95)], "#F2F6F2", stroke=None))
    s.append(poly([(x - 8, y - 72), (x - 8, y - 92), (x + 8, y - 82)], TERRA, stroke=None))
    # 카메라
    x, y = q(cx, cy, -0.24, 0.04)
    s.append(sh(cx, cy, -0.24, 0.08, 22, 11, "0.12"))
    s.append('<path d="M %.1f %.1f L %.1f %.1f M %.1f %.1f L %.1f %.1f M %.1f %.1f L %.1f %.1f" fill="none" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>'
             % (x, y - 34, x - 13, y + 3, x, y - 34, x + 13, y + 3, x, y - 34, x, y - 6, "#8E8478"))
    s.append(poly([(x - 12, y - 46), (x + 10, y - 50), (x + 11, y - 62), (x - 11, y - 58)], "#4E5A60", stroke=DARK_L))
    s.append(el(x + 10, y - 56, 4.5, 6.5, "#37434A", stroke=None))
    s.append(el(x + 11, y - 56, 2.2, 3.4, "#8FB2C4", stroke=None))
    # 마이크
    x, y = q(cx, cy, 0.00, 0.16)
    s.append(el(x, y, 11, 5, "#B8B2A6", stroke=OUT))
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#7E8A90" stroke-width="2.6"/>' % (x, y, x, y - 44))
    s.append(el(x + 1, y - 48, 5, 6.5, "#4E5A60", stroke=DARK_L))
    # 링 라이트
    x, y = q(cx, cy, 0.34, 0.02)
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#B9B2A4" stroke-width="2.4"/>' % (x, y, x, y - 36))
    s.append(el(x, y - 50, 14, 17, "none", stroke="#FFF6DC", sw=6))
    s.append(el(x, y - 50, 14, 17, "none", stroke="#E7D3A0", sw=1.4))
    # 편집 데스크
    s.append(box(cx, cy, -0.40, -0.32, 0.26, 0.18, 20, WOOD, WOOD_R, WOOD_L))
    s.append(monitor(cx, cy, -0.28, -0.24, 20, w=0.15, chart=False))
    s.append(plant(cx, cy, -0.38, 0.04, 0.85))
    s.append(lamp(cx, cy, 0.0, 0.04, q(cx, cy, 0, 0, H)[1] + 6, 18))
    return "".join(s)

def room_sales(cx, cy):
    H = 64
    base, (top, right, bot, left) = room_open(cx, cy, "#F0D3B0")
    s = [base, room_walls(cx, cy, H, top, right, left)]
    s.append(rug(cx, cy, 0.0, 0.16, 72, 36, "#F0DFCE"))
    # 상담 테이블
    x, y = q(cx, cy, 0.0, 0.06)
    s.append(sh(cx, cy, 0.0, 0.13, 34, 17, "0.12"))
    s.append(cyl(cx, cy, 0.0, 0.06, 25, 24, "#C6A87F", OAK, ry=13))
    s.append(paper(cx, cy, -0.06, 0.02, 14, 9, 8))
    s.append(paper(cx, cy, 0.02, 0.04, 12, 8, -10))
    s.append(mug(cx, cy, 0.10, 0.02, 24, SAGE))
    # 노트북 (테이블 위)
    x, y = q(cx, cy, -0.16, -0.02, 24)
    s.append(poly([(x - 12, y), (x + 8, y - 2), (x + 8, y - 4), (x - 12, y - 2)], "#EDE9E0", stroke=OUT))
    s.append(poly([(x - 12, y), (x + 8, y - 2), (x + 8, y - 16), (x - 12, y - 14)], "#BAC8CF", stroke="#98AAB5"))
    # 의자 두 개
    s.append(chair(cx, cy, -0.06, 0.30, SAGE, SAGE_R, SAGE_L, 15))
    s.append(chair(cx, cy, 0.02, -0.22, "#8E7C68", "#7A6957", "#6C5C4C", 15))
    # 전화기 (테이블)
    x, y = q(cx, cy, 0.16, 0.16, 24)
    s.append(poly([(x - 8, y), (x + 6, y - 2), (x + 6, y - 6), (x - 8, y - 4)], DARK, stroke=DARK_L))
    s.append('<path d="M %.1f %.1f q 6 -6 12 0" fill="none" stroke="%s" stroke-width="2.6"/>' % (x - 6, y - 7, DARK_L))
    # 벽 액자
    s.append(frames(cx, cy, -0.42, -0.10, 2, h=14))
    s.append(plant(cx, cy, 0.36, -0.06, 1.0))
    s.append(lamp(cx, cy, 0.0, 0.0, q(cx, cy, 0, 0, H)[1] + 6, 18))
    return "".join(s)

# ── 핀 좌표 ──────────────────────────────────────────────────────────
ANCHORS = [
    ("ceo", 492, 258, 4),
    ("ai", 742, 246, -34),
    ("finance", 348, 330, 10),
    ("studio", 636, 330, 10),
    ("pantry", 492, 402, 16),
    ("sales", 636, 474, 16),
]

def pin_positions():
    out = {}
    for rid, cx, cy, dy in ANCHORS:
        out[rid] = {"x": round((TX + S * cx) / 10.0, 1),
                    "y": round((TY + S * (cy + dy)) / 7.2, 1)}
    return out

def build():
    W, Hc = 1000, 720
    p = []
    p.append('<defs>'
             '<filter id="scene" x="-20%" y="-20%" width="150%" height="150%"><feDropShadow dx="0" dy="7" stdDeviation="7" flood-color="#8A7355" flood-opacity="0.18"/></filter>'
             '<filter id="softblur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3.4"/></filter>'
             '<filter id="bigblur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="11"/></filter>'
             '<radialGradient id="bg" cx="50%" cy="40%" r="64%">'
             '<stop offset="0%" stop-color="#FFFDF7"/><stop offset="70%" stop-color="#FAF5EA"/><stop offset="100%" stop-color="#F3EDDF"/>'
             '</radialGradient>'
             '</defs>')
    p.append('<rect width="%d" height="%d" fill="url(#bg)"/>' % (W, Hc))
    for (xx, yy, rr, oo) in [(96, 132, 4, "0.10"), (912, 96, 5, "0.09"), (120, 604, 6, "0.07"),
                             (916, 646, 4, "0.08"), (500, 56, 3, "0.06")]:
        p.append('<circle cx="%d" cy="%d" r="%d" fill="#C9A87C" opacity="%s"/>' % (xx, yy, rr, oo))
    p.append('<ellipse cx="505" cy="452" rx="322" ry="140" fill="#B79C77" opacity="0.13" filter="url(#bigblur)"/>')

    # 뒤 → 앞
    p.append(room_ai(742, 246))
    p.append(poly([(700, 300), (726, 288), (734, 292), (710, 306)], "#EAD8BC"))
    p.append(room_ceo(492, 258))
    p.append(room_studio(636, 330))
    p.append(room_finance(348, 330))
    p.append(room_pantry(492, 402))
    p.append(room_sales(636, 474))

    # 바닥 포인트
    p.append(el(300, 470, 46, 20, "#DCE7D4", op="0.6", stroke=None))
    p.append(plant(286, 458, 0, 0, 0.78))
    p.append(el(852, 452, 40, 18, "#E6EBD9", op="0.65", stroke=None))
    p.append(el(160, 398, 34, 15, "#EDE3D0", op="0.7", stroke=None))

    body = "".join(p)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" '
            'aria-label="정무경의 가상 사무실 아이소메트릭 지도">'
            '<g filter="url(#scene)" transform="translate(%.1f,%.1f) scale(%.2f)">%s</g></svg>'
            % (W, Hc, W, Hc, TX, TY, S, body))

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "office.svg")
    svg = build()
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    pins = os.path.join(os.path.dirname(os.path.abspath(out)), "pins.json")
    with open(pins, "w", encoding="utf-8") as f:
        json.dump(pin_positions(), f, ensure_ascii=False, indent=2)
    print("wrote", out, len(svg), "bytes")
    print("pins", json.dumps(pin_positions(), ensure_ascii=False))
