#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""정무경의 가상 사무실 — 아이소메트릭 디오라마 SVG 생성기.

좌표계: 방 중심을 원점으로 하는 로컬 (u, v) 평면.
  화면 x = cx + (u - v) * A
  화면 y = cy + (u + v) * B      (A = 132, B = 66 → 2:1 디메트릭)
높이는 화면 y 에서 그대로 뺀다.
"""

A = 132.0
B = 66.0

# ── 팔레트 ──────────────────────────────────────────────────────────
CREAM = "#F6F3EB"
WALL = "#FBF6EC"
WALL_L = "#F1E7D5"
WALL_TOP = "#D9C6A6"
FLOOR = "#EBD9B9"
FLOOR_L = "#E1CBA6"
SLAB = "#D3BC96"
SLAB_D = "#BFA679"

WOOD_T = "#E2C39B"
WOOD_R = "#CBA87C"
WOOD_L = "#B9955F"
OAK_T = "#EBD6B6"
OAK_R = "#D8C09B"
OAK_L = "#C2A87F"

DARK = "#6E5B47"
INK = "#4A3D30"
TERRA = "#DE9173"
TERRA_D = "#C7775B"
SAGE = "#A9C0A1"
SAGE_D = "#8CA888"
MUST = "#E9C86C"
SKY = "#A9C6DA"
PINK = "#E8B3B2"
CREAM_W = "#FFFCF5"
WHITE = "#FFFDF8"

ROOMS = []

def q(cx, cy, u, v, h=0.0):
    return (cx + (u - v) * A, cy + (u + v) * B - h)

def poly(pts, fill, op=None, stroke=None, sw=0, extra=""):
    s = " ".join("%.1f,%.1f" % (x, y) for x, y in pts)
    a = ' opacity="%s"' % op if op is not None else ""
    st = ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (stroke, sw) if stroke else ""
    return '<polygon points="%s" fill="%s"%s%s%s/>' % (s, fill, a, st, (" " + extra) if extra else "")

def path(d, fill="none", op=None, stroke=None, sw=0, extra=""):
    a = ' opacity="%s"' % op if op is not None else ""
    st = ' stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"' % (stroke, sw) if stroke else ""
    return '<path d="%s" fill="%s"%s%s%s/>' % (d, fill, a, st, (" " + extra) if extra else "")

def ellipse(cx, cy, rx, ry, fill, op=None, extra=""):
    a = ' opacity="%s"' % op if op is not None else ""
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"%s%s/>' % (cx, cy, rx, ry, fill, a, (" " + extra) if extra else "")

def box(cx, cy, u0, v0, du, dv, h, top, right, left, op=None, radius=0.0):
    """로컬 (u0,v0) 에서 (du,dv) 크기, 높이 h 픽셀의 육면체."""
    C1 = q(cx, cy, u0, v0)
    C2 = q(cx, cy, u0 + du, v0)
    C3 = q(cx, cy, u0 + du, v0 + dv)
    C4 = q(cx, cy, u0, v0 + dv)
    def up(p, d=h):
        return (p[0], p[1] - d)
    out = []
    out.append(poly([C2, C3, up(C3), up(C2)], right, op))       # 오른쪽 면
    out.append(poly([C3, C4, up(C4), up(C3)], left, op))        # 왼쪽 면
    out.append(poly([up(C1), up(C2), up(C3), up(C4)], top, op))  # 윗면
    return "".join(out)

def cyl(cx, cy, u, v, r, h, side, top, ry=None, op=None, stroke=None, sw=0):
    ry = r * 0.5 if ry is None else ry
    x, y = q(cx, cy, u, v)
    out = []
    out.append(path("M %.1f %.1f L %.1f %.1f A %.1f %.1f 0 0 0 %.1f %.1f L %.1f %.1f Z" % (
        x - r, y, x - r, y - h, r, ry, x + r, y - h, x + r, y), fill=side, op=op,
        stroke=stroke, sw=sw))
    out.append(ellipse(x, y - h, r, ry, top, op=op, extra=('stroke="%s" stroke-width="%s"' % (stroke, sw)) if stroke else ""))
    return "".join(out)

def shadow(cx, cy, u, v, rx, ry, op="0.10"):
    x, y = q(cx, cy, u, v)
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#8B7355" opacity="%s" filter="url(#softblur)"/>' % (x, y, rx, ry, op)

def plant(cx, cy, u, v, scale=1.0, leaf=SAGE):
    r = 13 * scale
    h = 20 * scale
    out = [shadow(cx, cy, u + 0.02, v + 0.02, r * 1.5, r * 0.8, "0.08")]
    out.append(cyl(cx, cy, u, v, r, h, TERRA_D, TERRA))
    x, y = q(cx, cy, u, v)
    y0 = y - h
    for dx, dy, rx, ry, ang in [(-7, -12, 12 * scale, 6 * scale, -35), (7, -13, 12 * scale, 6 * scale, 35),
                                (0, -22, 11 * scale, 5.5 * scale, 0), (-2, -30, 8 * scale, 4 * scale, -12)]:
        out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" transform="rotate(%s %.1f %.1f)"/>' % (
            x + dx * scale, y0 + dy * scale, rx, ry, leaf, ang, x + dx * scale, y0 + dy * scale))
    return "".join(out)

def lamp(cx, cy, u, v, top_y, drop=58):
    x, y = q(cx, cy, u, v)
    y2 = top_y
    out = ['<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#C9B593" stroke-width="2.2"/>' % (x, y2, x, y2 + drop)]
    out.append(path("M %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (x - 15, y2 + drop + 14, x + 15, y2 + drop + 14, x, y2 + drop), fill=MUST))
    out.append(ellipse(x, y2 + drop + 15, 6, 3, "#FFF0C4"))
    return "".join(out)

def wallboard(cx, cy, u, v, w, h, color, frame=WHITE, side="left"):
    """벽에 걸린 액자/보드."""
    if side == "left":   # u = 고정, v 변화
        p1 = q(cx, cy, u, v, h * 0)
        p2 = q(cx, cy, u, v + w / A * 0.0, 0)
        # 직접 4점 구성
        a0 = q(cx, cy, u, -0.02, 62)
        a1 = q(cx, cy, u, 0.30, 62)
        a2 = q(cx, cy, u, 0.30, 62 + h)
        a3 = q(cx, cy, u, -0.02, 62 + h)
    else:
        a0 = q(cx, cy, -0.02, v, 62)
        a1 = q(cx, cy, 0.30, v, 62)
        a2 = q(cx, cy, 0.30, v, 62 + h)
        a3 = q(cx, cy, -0.02, v, 62 + h)
    return poly([a0, a1, a2, a3], frame)

# ── 방 ──────────────────────────────────────────────────────────────
def room_open(cx, cy, H, floor=FLOOR, wall=WALL, wall_r=WALL_L, inset=9.0, slab=13.0):
    Ai = A - inset
    Bi = B - inset * 0.5
    top = (cx, cy - Bi)
    right = (cx + Ai, cy)
    bot = (cx, cy + Bi)
    left = (cx - Ai, cy)
    out = []
    out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#9A8163" opacity="0.13" filter="url(#bigblur)"/>' % (
        cx + 6, cy + B * 0.92, A * 1.02, B * 0.78))
    # 슬래브 옆면
    out.append(poly([left, bot, (bot[0], bot[1] + slab), (left[0], left[1] + slab)], SLAB))
    out.append(poly([bot, right, (right[0], right[1] + slab), (bot[0], bot[1] + slab)], SLAB_D))
    out.append(poly([top, right, bot, left], floor))
    # 벽 밑 그늘 (깊이감)
    for a, b in ((top, right), (top, left)):
        mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
        vx, vy = cx - mx, cy - my
        L = (vx * vx + vy * vy) ** 0.5 or 1.0
        ox, oy = vx / L * 18, vy / L * 18
        out.append(poly([a, b, (b[0] + ox, b[1] + oy), (a[0] + ox, a[1] + oy)], "#C9AF86", "0.20"))
    return "|".join(out), (top, right, bot, left)

def room_walls(cx, cy, H, top, right, left, wall=WALL, wall_r=WALL_L):
    out = []
    # 오른쪽(뒤) 벽: top→right
    w1 = [(top[0], top[1]), (right[0], right[1]), (right[0], right[1] - H), (top[0], top[1] - H)]
    out.append(poly(w1, wall_r))
    # 왼쪽(뒤) 벽: top→left
    w2 = [(top[0], top[1]), (left[0], left[1]), (left[0], left[1] - H), (top[0], top[1] - H)]
    out.append(poly(w2, wall))
    # 벽 상단 마감
    out.append(poly([(top[0], top[1] - H), (right[0], right[1] - H), (right[0], right[1] - H - 7), (top[0], top[1] - H - 7)], WALL_TOP))
    out.append(poly([(top[0], top[1] - H), (left[0], left[1] - H), (left[0], left[1] - H - 7), (top[0], top[1] - H - 7)], "#EFE3CD"))
    # 안쪽 벽 하단 걸레받이
    out.append(poly([(top[0], top[1] - 10), (right[0], right[1] - 10), (right[0], right[1]), (top[0], top[1])], "#F7F1E4"))
    out.append(poly([(top[0], top[1] - 10), (left[0], left[1] - 10), (left[0], left[1]), (top[0], top[1])], "#FBF6EC"))
    return "".join(out)

def rug(cx, cy, u, v, rx, ry, fill, op="0.9"):
    x, y = q(cx, cy, u, v)
    out = [ellipse(x, y, rx, ry, fill, op=op)]
    out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="none" stroke="#FFFFFF" stroke-width="3" opacity="0.55"/>' % (x, y, rx * 0.82, ry * 0.82))
    return "".join(out)

def desk(cx, cy, u0, v0, du, dv, top=WOOD_T, right=WOOD_R, left=WOOD_L, h=30):
    out = [shadow(cx, cy, u0 + du / 2 + 0.02, v0 + dv / 2 + 0.03, (du + dv) * A * 0.52, (du + dv) * B * 0.6, "0.12")]
    # 다리
    for (uu, vv) in [(u0 + 0.03, v0 + 0.03), (u0 + du - 0.03, v0 + 0.03), (u0 + du - 0.03, v0 + dv - 0.03)]:
        out.append(box(cx, cy, uu, vv, 0.05, 0.05, h - 6, left, left, left))
    out.append(box(cx, cy, u0, v0, du, dv, 7, top, right, left))
    return "".join(out)

def laptop(cx, cy, u, v, scale=1.0):
    out = []
    out.append(box(cx, cy, u, v, 0.20, 0.14, 3, "#EDE8DE", "#D8D2C6", "#C6C0B4"))
    px, py = q(cx, cy, u + 0.10, v + 0.145, 3)
    out.append(poly([(px - 26 * scale, py), (px + 20 * scale, py - 6 * scale), (px + 20 * scale, py - 32 * scale), (px - 26 * scale, py - 26 * scale)], "#B9C6CE"))
    out.append(poly([(px - 23 * scale, py - 2 * scale), (px + 17 * scale, py - 7 * scale), (px + 17 * scale, py - 29 * scale), (px - 23 * scale, py - 24 * scale)], "#DCE9EF"))
    return "".join(out)

def monitor(cx, cy, u, v, w=0.26, chart=True, panel="#3E4A50"):
    x, y = q(cx, cy, u, v)
    out = [box(cx, cy, u - 0.02, v - 0.02, 0.06, 0.06, 16, "#BDB6A9", "#A79F92", "#8F8779")]
    out.append(box(cx, cy, u - w / 2, v - 0.012, w, 0.03, 8, "#8C857A", "#7A736A", "#6A635A"))  # 받침
    x, y = q(cx, cy, u, v, 20)
    ww = w * A * 1.28
    hh = ww * 0.62
    out.append(poly([(x - ww / 2, y), (x + ww / 2, y - 6), (x + ww / 2, y - 6 - hh), (x - ww / 2, y - hh)], panel))
    out.append(poly([(x - ww / 2 + 4, y - 4), (x + ww / 2 - 4, y - 9), (x + ww / 2 - 4, y - 9 - hh + 8), (x - ww / 2 + 4, y - hh + 8)], "#EAF2F2"))
    if chart:
        bars = [(0.18, 0.35, SKY), (0.42, 0.55, SAGE), (0.66, 0.78, TERRA)]
        for fx, fh, col in bars:
            bx = x - ww / 2 + 6 + fx * (ww - 12)
            bw = 6
            bh = fh * (hh - 16)
            by = y - 12
            out.append(poly([(bx, by), (bx + bw, by - 2), (bx + bw, by - 2 - bh), (bx, by - bh)], col))
    return "".join(out)

def chair(cx, cy, u, v, col=TERRA, h=22):
    out = [shadow(cx, cy, u + 0.01, v + 0.02, 26, 13, "0.10")]
    out.append(box(cx, cy, u - 0.075, v - 0.075, 0.15, 0.15, h, col, TERRA_D, TERRA_D))
    out.append(box(cx, cy, u - 0.075, v - 0.11, 0.15, 0.045, h + 20, col, TERRA_D, TERRA_D))
    return "".join(out)

def shelf(cx, cy, u, v, du=0.34, dv=0.10, h=86):
    out = [box(cx, cy, u0 := u, v, du, dv, h, OAK_T, OAK_R, OAK_L)]
    # 책
    cols = [TERRA, SAGE, MUST, SKY, PINK, TERRA_D]
    x0, y0 = q(cx, cy, u + 0.03, v + 0.05)
    for row in range(3):
        by = y0 - 16 - row * 26
        for i in range(5):
            bx = x0 + i * 9 + row * 3
            out.append(poly([(bx, by), (bx + 7, by - 1.5), (bx + 7, by - 17), (bx, by - 15.5)], cols[(i + row) % len(cols)]))
    return "".join(out)

def easel_board(cx, cy, u, v):
    """이젤 위 화이트보드(스튜디오 촬영 화면)."""
    x, y = q(cx, cy, u, v)
    out = [shadow(cx, cy, u, v + 0.02, 44, 20, "0.10")]
    out.append(path("M %.1f %.1f L %.1f %.1f M %.1f %.1f L %.1f %.1f M %.1f %.1f L %.1f %.1f" % (
        x - 26, y, x - 14, y - 74, x + 26, y, x + 14, y - 74, x, y + 4, x, y - 74), stroke="#B9955F", sw=5))
    out.append(poly([(x - 34, y - 70), (x + 30, y - 78), (x + 30, y - 132), (x - 34, y - 124)], "#5C666B"))
    out.append(poly([(x - 30, y - 74), (x + 26, y - 81), (x + 26, y - 128), (x - 30, y - 121)], "#EFF3F0"))
    out.append(path("M %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (x - 8, y - 88, x - 8, y - 112, x + 10, y - 100), fill=TERRA))
    return "".join(out)

def camera_rig(cx, cy, u, v):
    x, y = q(cx, cy, u, v)
    out = [shadow(cx, cy, u, v + 0.02, 30, 15, "0.11")]
    out.append(path("M %.1f %.1f L %.1f %.1f M %.1f %.1f L %.1f %.1f M %.1f %.1f L %.1f %.1f" % (
        x, y - 46, x - 18, y + 4, x, y - 46, x + 18, y + 4, x, y - 46, x, y - 6), stroke="#8E8478", sw=3.4))
    out.append(poly([(x - 18, y - 66), (x + 12, y - 72), (x + 14, y - 88), (x - 16, y - 82)], "#4E5A60"))
    out.append(ellipse(x + 12, y - 80, 6, 9, "#37434A"))
    out.append(ellipse(x + 13, y - 80, 3, 5, "#8FB2C4"))
    out.append(poly([(x - 26, y - 74), (x - 16, y - 76), (x - 15, y - 84), (x - 25, y - 82)], "#6B7780"))
    return "".join(out)

def mic_stand(cx, cy, u, v, col="#7E8A90"):
    x, y = q(cx, cy, u, v)
    out = [shadow(cx, cy, u, v + 0.01, 18, 9, "0.09")]
    out.append(ellipse(x, y, 15, 7, "#B8B2A6"))
    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="3.4"/>' % (x, y, x, y - 62, col))
    out.append(ellipse(x + 2, y - 68, 7, 9, "#4E5A60"))
    return "".join(out)

def ring_light(cx, cy, u, v):
    x, y = q(cx, cy, u, v)
    out = ['<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#B9B2A4" stroke-width="3"/>' % (x, y, x, y - 52)]
    out.append('<ellipse cx="%.1f" cy="%.1f" rx="20" ry="24" fill="none" stroke="#FFF6DC" stroke-width="7"/>' % (x, y - 74))
    out.append('<ellipse cx="%.1f" cy="%.1f" rx="20" ry="24" fill="none" stroke="#EAD9A8" stroke-width="2" opacity="0.7"/>' % (x, y - 74))
    return "".join(out)

def potted_desk_plant(cx, cy, u, v):
    x, y = q(cx, cy, u, v)
    out = [cyl(cx, cy, u, v, 7, 11, "#C9BFB0", "#DED5C6")]
    for dx, dy, rx, ry, ang in [(-3, -6, 8, 4, -40), (3, -7, 8, 4, 40), (0, -12, 7, 3.5, 0)]:
        out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" transform="rotate(%s %.1f %.1f)"/>' % (
            x + dx, y - 11 + dy, rx, ry, SAGE_D if ang < 0 else SAGE, ang, x + dx, y - 11 + dy))
    return "".join(out)

def coffee_machine(cx, cy, u, v):
    out = [box(cx, cy, u, v, 0.13, 0.09, 34, "#EDEAE2", "#D9D4C9", "#C3BEB2")]
    x, y = q(cx, cy, u + 0.065, v + 0.02, 34)
    out.append(poly([(x - 7, y), (x + 7, y - 2), (x + 7, y - 12), (x - 7, y - 10)], "#5F5A52"))
    out.append(cyl(cx, cy, u + 0.055, v + 0.055, 4.5, 7, CREAM_W, WHITE))
    out.append(ellipse(x - 2, y - 30, 3, 2.4, "#C46B4E"))
    return "".join(out)

def fridge(cx, cy, u, v):
    out = [box(cx, cy, u, v, 0.16, 0.13, 64, "#F2F0E9", "#DEDCD3", "#C8C6BC")]
    x, y = q(cx, cy, u + 0.16, v + 0.065, 40)
    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#B9B6AC" stroke-width="2.4"/>' % (x + 3, y + 8, x + 3, y + 26))
    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#B9B6AC" stroke-width="2.4"/>' % (x + 3, y + 32, x + 3, y + 44))
    return "".join(out)

def picket_fence(cx, cy, u0, v0, du, dv, n=5):
    out = []
    for i in range(n):
        t = i / (n - 1.0)
        uu = u0 + du * t
        vv = v0 + dv * t
        box(cx, cy, uu, vv, 0.10, 0.012, 30, OAK_T, OAK_R, OAK_L)
    return "".join(out)


# ── 개별 방 구성 ────────────────────────────────────────────────────
def room_ceo(cx, cy):
    H = 118
    base, (top, right, bot, left) = room_open(cx, cy, H)
    s = [base, room_walls(cx, cy, H, top, right, left)]
    s.append(rug(cx, cy, 0.02, 0.10, 96, 48, "#EFE0CB"))
    # 책상 (뒤쪽)
    s.append(desk(cx, cy, -0.30, -0.34, 0.62, 0.26, h=32))
    s.append(laptop(cx, cy, -0.10, -0.29))
    # 트로피
    x, y = q(cx, cy, 0.16, -0.26, 32)
    s.append(cyl(cx, cy, 0.16, -0.26, 8, 8, "#C9A94E", MUST))
    s.append(path("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (
        x - 9, y - 8, x - 11, y - 24, x + 11, y - 24, x + 9, y - 8, x + 6, y - 8, x - 6, y - 8), fill=MUST))
    s.append(potted_desk_plant(cx, cy, 0.28, -0.16))
    # 대표 의자
    s.append(chair(cx, cy, -0.02, 0.06, "#7E6E5C", 24))
    # 책장 (오른쪽 벽)
    s.append(shelf(cx, cy, 0.10, -0.44, du=0.34, dv=0.12, h=92))
    # 벽면 달력(무지 프레임)
    x, y = q(cx, cy, 0.40, -0.28, 62)
    s.append(poly([(x - 13, y), (x + 15, y - 7), (x + 15, y - 46), (x - 13, y - 39)], "#FFFDF6"))
    s.append(poly([(x - 13, y - 30), (x + 15, y - 37), (x + 15, y - 42), (x - 13, y - 35)], TERRA))
    s.append(plant(cx, cy, -0.40, -0.02, 1.0))
    s.append(lamp(cx, cy, -0.05, -0.05, q(cx, cy, -0.05, -0.05, H)[1] + 6, 46))
    return "".join(s)

def room_ai(cx, cy, A2=96.0, B2=48.0):
    global A, B
    oldA, oldB = A, B
    A, B = A2, B2
    H = 82
    base, (top, right, bot, left) = room_open(cx, cy, H, floor="#EFE7D9")
    s = [base, room_walls(cx, cy, H, top, right, left)]
    # 서버 랙
    s.append(box(cx, cy, -0.34, -0.34, 0.20, 0.16, 62, "#5D6C74", "#48555C", "#3C484E"))
    x, y = q(cx, cy, -0.14, -0.18, 50)
    for i in range(3):
        s.append(poly([(x - 9, y - i * 12), (x + 2, y - i * 12 - 2), (x + 2, y - i * 12 - 8), (x - 9, y - i * 12 - 6)], "#8FD3B6"))
    # 모니터
    s.append(box(cx, cy, 0.06, -0.30, 0.16, 0.12, 12, "#BDB6A9", "#A79F92", "#8F8779"))
    x, y = q(cx, cy, 0.14, -0.24, 12)
    s.append(poly([(x - 22, y), (x + 8, y - 6), (x + 8, y - 32), (x - 22, y - 26)], "#4B5A62"))
    s.append(poly([(x - 19, y - 3), (x + 5, y - 8), (x + 5, y - 28), (x - 19, y - 23)], "#93D6E8"))
    # 로봇
    x, y = q(cx, cy, 0.02, 0.12)
    s.append(shadow(cx, cy, 0.02, 0.16, 22, 11, "0.12"))
    s.append(poly([(x - 14, y - 22), (x + 12, y - 27), (x + 13, y - 10), (x - 13, y - 5)], "#FDFBF4"))
    s.append(path("M %.1f %.1f L %.1f %.1f L %.1f %.1f Z" % (x - 14, y - 22, x + 12, y - 27, x - 1, y - 40), fill="#F3EFE4"))
    s.append(ellipse(x - 1, y - 38, 17, 15, "#FDFBF4"))
    s.append(ellipse(x - 7, y - 38, 3.6, 4.2, "#4B5A62"))
    s.append(ellipse(x + 5, y - 40, 3.6, 4.2, "#4B5A62"))
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#C9C3B6" stroke-width="2.4"/>' % (x - 1, y - 52, x - 1, y - 60))
    s.append(ellipse(x - 1, y - 62, 4, 4, TERRA))
    s.append(cyl(cx, cy, 0.30, -0.30, 8, 12, TERRA_D, TERRA))
    A, B = oldA, oldB
    return "".join(s)

def room_finance(cx, cy):
    H = 112
    base, (top, right, bot, left) = room_open(cx, cy, H)
    s = [base, room_walls(cx, cy, H, top, right, left)]
    s.append(rug(cx, cy, 0.0, 0.10, 88, 44, "#E7EADF"))
    s.append(desk(cx, cy, -0.32, -0.32, 0.60, 0.25, h=31))
    s.append(monitor(cx, cy, -0.12, -0.30, w=0.26, chart=True))
    # 금고
    s.append(box(cx, cy, 0.24, -0.30, 0.16, 0.14, 46, "#9DB0A8", "#84998F", "#71857C"))
    x, y = q(cx, cy, 0.40, -0.22, 30)
    s.append(ellipse(x, y, 5, 5, "#DDE6E0"))
    # 저금통
    x, y = q(cx, cy, -0.02, 0.12)
    s.append(shadow(cx, cy, -0.02, 0.16, 24, 12, "0.10"))
    s.append(ellipse(x, y - 14, 20, 14, PINK))
    s.append(ellipse(x + 18, y - 12, 5, 4, "#D89494"))
    s.append('<rect x="%.1f" y="%.1f" width="10" height="3" rx="1.5" fill="#C77F7F"/>' % (x - 6, y - 27))
    s.append(path("M %.1f %.1f l -5 -8 l 10 0 Z" % (x - 20, y - 20), fill=PINK))
    # 계산기
    s.append(box(cx, cy, -0.30, 0.00, 0.14, 0.10, 6, "#6F7A80", "#5E686E", "#4F585D"))
    x, y = q(cx, cy, -0.24, 0.05, 6)
    for r in range(3):
        for c in range(3):
            s.append('<circle cx="%.1f" cy="%.1f" r="1.8" fill="#C9D6DA"/>' % (x - 6 + c * 7, y - 4 + r * 5))
    s.append(plant(cx, cy, -0.40, -0.02, 1.0))
    s.append(chair(cx, cy, -0.04, 0.04, SAGE_D, 22))
    # 서류 캐비닛
    s.append(box(cx, cy, 0.06, -0.44, 0.26, 0.14, 74, "#EADFCB", "#D6C7AE", "#C0AF94"))
    s.append(lamp(cx, cy, 0.0, -0.06, q(cx, cy, 0, 0, H)[1] + 6, 44))
    return "".join(s)

def room_pantry(cx, cy):
    H = 112
    base, (top, right, bot, left) = room_open(cx, cy, H, floor="#F0E4CE")
    s = [base, room_walls(cx, cy, H, top, right, left)]
    s.append(rug(cx, cy, 0.02, 0.12, 92, 46, "#F2E3D6"))
    # 카운터 (왼쪽)
    s.append(desk(cx, cy, -0.40, -0.34, 0.50, 0.24, top=CREAM_W, right="#E6DCC9", left="#D3C7B0", h=36))
    s.append(coffee_machine(cx, cy, -0.30, -0.26))
    s.append(cyl(cx, cy, -0.10, -0.24, 5, 6, CREAM_W, WHITE))
    s.append(cyl(cx, cy, -0.02, -0.20, 5, 6, TERRA, TERRA_D))
    # 냉장고 (오른쪽)
    s.append(fridge(cx, cy, 0.24, -0.38))
    # 둥근 테이블
    x, y = q(cx, cy, -0.02, 0.10)
    s.append(shadow(cx, cy, -0.02, 0.14, 40, 20, "0.10"))
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#C2A176" stroke-width="6"/>' % (x, y - 4, x, y + 6))
    s.append(ellipse(x, y - 26, 38, 19, "#E6C7A2"))
    s.append(ellipse(x, y - 29, 38, 19, OAK_T))
    s.append(ellipse(x - 6, y - 31, 7, 4, WHITE))
    s.append(ellipse(x + 8, y - 33, 6, 3.4, "#EFD9C0"))
    # 스툴
    for (uu, vv) in [(-0.22, 0.02), (0.18, 0.04)]:
        xx, yy = q(cx, cy, uu, vv)
        s.append(cyl(cx, cy, uu, vv, 12, 20, "#CDB995", "#E4D3B4"))
    s.append(plant(cx, cy, -0.40, 0.06, 1.1))
    s.append(lamp(cx, cy, -0.02, 0.04, q(cx, cy, 0, 0, H)[1] + 6, 48))
    return "".join(s)

def room_studio(cx, cy):
    H = 112
    base, (top, right, bot, left) = room_open(cx, cy, H, floor="#EFE3D2")
    s = [base, room_walls(cx, cy, H, top, right, left)]
    s.append(rug(cx, cy, 0.0, 0.12, 86, 43, "#E9E3EA"))
    s.append(easel_board(cx, cy, 0.16, -0.24))
    s.append(camera_rig(cx, cy, -0.22, 0.02))
    s.append(mic_stand(cx, cy, 0.06, 0.10))
    s.append(ring_light(cx, cy, 0.34, 0.02))
    # 책상 + 편집 모니터
    s.append(desk(cx, cy, -0.40, -0.32, 0.34, 0.22, h=28))
    s.append(monitor(cx, cy, -0.26, -0.30, w=0.20, chart=False, panel="#4A545A"))
    s.append(plant(cx, cy, -0.42, -0.02, 0.9))
    s.append(lamp(cx, cy, 0.0, 0.0, q(cx, cy, 0, 0, H)[1] + 6, 46))
    return "".join(s)

def room_sales(cx, cy):
    H = 112
    base, (top, right, bot, left) = room_open(cx, cy, H, floor="#EFE2CC")
    s = [base, room_walls(cx, cy, H, top, right, left)]
    s.append(rug(cx, cy, 0.02, 0.12, 90, 45, "#EEDFD0"))
    # 상담 테이블
    x, y = q(cx, cy, 0.02, 0.02)
    s.append(shadow(cx, cy, 0.02, 0.08, 46, 23, "0.11"))
    s.append(cyl(cx, cy, 0.02, 0.02, 34, 30, "#C6A87F", OAK_T, ry=17))
    # 서류
    s.append(poly([(x - 16, y - 32), (x + 6, y - 37), (x + 8, y - 33), (x - 14, y - 28)], WHITE))
    s.append(poly([(x - 12, y - 34), (x + 2, y - 37), (x + 4, y - 34), (x - 10, y - 31)], "#F0EADF"))
    # 노트북
    s.append(box(cx, cy, -0.16, -0.06, 0.16, 0.11, 4, "#EDE8DE", "#D8D2C6", "#C6C0B4"))
    s.append(chair(cx, cy, -0.02, 0.26, "#7E6E5C", 22))
    s.append(chair(cx, cy, 0.06, -0.24, SAGE_D, 22))
    # 전화기
    s.append(box(cx, cy, 0.14, 0.10, 0.13, 0.10, 8, "#5E686E", "#4F585D", "#414A4F"))
    x2, y2 = q(cx, cy, 0.20, 0.14, 8)
    s.append(path("M %.1f %.1f q 8 -9 16 0" % (x2 - 8, y2 - 2), stroke="#3E474C", sw=4))
    # 벽면 자격증 액자 2개
    for i, off in enumerate([0.10, 0.34]):
        x3, y3 = q(cx, cy, off, -0.42, 60)
        s.append(poly([(x3 - 12, y3), (x3 + 14, y3 - 6), (x3 + 14, y3 - 34), (x3 - 12, y3 - 28)], WHITE))
        s.append(poly([(x3 - 8, y3 - 6), (x3 + 10, y3 - 10), (x3 + 10, y3 - 24), (x3 - 8, y3 - 20)], "#F1E9D8"))
    s.append(plant(cx, cy, -0.40, 0.04, 1.05))
    s.append(lamp(cx, cy, 0.0, 0.02, q(cx, cy, 0, 0, H)[1] + 6, 46))
    return "".join(s)


S = 1.40          # 장면 확대 배율 (방을 화면 가득 채움)
TX = -248.0
TY = -88.0

ANCHORS = [
    ("ceo", 492, 258, 10),
    ("ai", 742, 246, -42),
    ("finance", 348, 330, 6),
    ("studio", 636, 330, 6),
    ("pantry", 492, 402, 10),
    ("sales", 636, 474, 10),
]


def pin_positions():
    out = {}
    for rid, cx, cy, dy in ANCHORS:
        x = TX + S * cx
        y = TY + S * (cy + dy)
        out[rid] = {"x": round(x / 10.0, 1), "y": round(y / 7.2, 1)}
    return out


def build():
    W, Hc = 1000, 720
    parts = []
    parts.append('<defs>'
                 '<filter id="softblur" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="4"/></filter>'
                 '<filter id="bigblur" x="-50%%" y="-50%%" width="200%%" height="200%%"><feGaussianBlur stdDeviation="9"/></filter>'
                 '<radialGradient id="bg" cx="50%%" cy="42%%" r="62%%">'
                 '<stop offset="0%%" stop-color="#FFFDF8"/><stop offset="72%%" stop-color="#FAF6ED"/><stop offset="100%%" stop-color="#F4EFE3"/>'
                 '</radialGradient>'
                 '<linearGradient id="wallL" x1="0" y1="0" x2="0" y2="1">'
                 '<stop offset="0%%" stop-color="#FDF9F1"/><stop offset="100%%" stop-color="#F6EEE0"/></linearGradient>'
                 '<linearGradient id="floorG" x1="0" y1="0" x2="1" y2="1">'
                 '<stop offset="0%%" stop-color="#F3E7D3"/><stop offset="100%%" stop-color="#EBDCC3"/></linearGradient>'
                 '</defs>')
    parts.append('<rect width="%d" height="%d" fill="url(#bg)"/>' % (W, Hc))
    # 배경 장식 점
    for (xx, yy, rr, oo) in [(120, 150, 4, "0.10"), (880, 120, 5, "0.09"), (140, 560, 6, "0.07"),
                             (900, 640, 4, "0.08"), (500, 80, 3, "0.07")]:
        parts.append('<circle cx="%d" cy="%d" r="%d" fill="#C9A87C" opacity="%s"/>' % (xx, yy, rr, oo))
    # 바닥 그림자(전체)
    parts.append('<ellipse cx="505" cy="470" rx="330" ry="150" fill="#B79C77" opacity="0.10" filter="url(#bigblur)"/>')

    # 뒤 → 앞 순서
    parts.append(room_ai(742, 246, 96, 48))
    # AI 부스 연결 다리
    parts.append(poly([(700, 300), (726, 288), (734, 292), (710, 306)], "#E7D6BC"))

    parts.append(room_ceo(492, 258))
    parts.append(room_studio(636, 330))
    parts.append(room_finance(348, 330))
    parts.append(room_pantry(492, 402))
    parts.append(room_sales(636, 474))

    # 바닥 잔디/포인트
    parts.append('<ellipse cx="330" cy="470" rx="60" ry="26" fill="#DCE7D4" opacity="0.55"/>')
    parts.append(plant(300, 452, 0, 0, 0.9))
    parts.append('<ellipse cx="838" cy="470" rx="52" ry="24" fill="#E5EAD9" opacity="0.6"/>')
    parts.append('<ellipse cx="150" cy="430" rx="44" ry="20" fill="#EDE3D0" opacity="0.7"/>')

    body = "".join(parts)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="가상 사무실 아이소메트릭 지도">'
           '<g transform="translate(%.1f,%.1f) scale(%.2f)">%s</g></svg>'
           % (W, Hc, W, Hc, TX, TY, S, body))
    return svg

if __name__ == "__main__":
    import sys, json, os
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "office.svg")
    svg = build()
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    pins = os.path.join(os.path.dirname(os.path.abspath(out)), "pins.json")
    with open(pins, "w", encoding="utf-8") as f:
        json.dump(pin_positions(), f, ensure_ascii=False, indent=2)
    print("wrote", out, len(svg), "bytes / pins", pin_positions())
