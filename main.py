#!/usr/bin/env python3
"""Sleepy owl barista pouring a crooked-heart latte. Stdlib-only PNG painter."""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def clamp(v): return 0 if v < 0 else 255 if v > 255 else int(v)
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def put(x, y, col, a=1.0):
    if 0 <= x < W and 0 <= y < H and a > 0:
        i = (y * W + x) * 3
        if a >= 1:
            px[i], px[i+1], px[i+2] = clamp(col[0]), clamp(col[1]), clamp(col[2])
        else:
            px[i]   = clamp(px[i]   * (1-a) + col[0] * a)
            px[i+1] = clamp(px[i+1] * (1-a) + col[1] * a)
            px[i+2] = clamp(px[i+2] * (1-a) + col[2] * a)

def bbox(x0, y0, x1, y1):
    return max(0, int(math.floor(x0))), max(0, int(math.floor(y0))), \
           min(W-1, int(math.ceil(x1))), min(H-1, int(math.ceil(y1)))

def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0, grad=None):
    r = max(rx, ry) + 2
    x0, y0, x1, y1 = bbox(cx-r, cy-r, cx+r, cy+r)
    cs, sn = math.cos(rot), math.sin(rot)
    for y in range(y0, y1+1):
        for x in range(x0, x1+1):
            dx, dy = x-cx, y-cy
            u = (dx*cs + dy*sn) / rx
            v = (-dx*sn + dy*cs) / ry
            d = u*u + v*v
            if d < 1.04:
                aa = a * min(1.0, max(0.0, (1.0-math.sqrt(d)) * min(rx, ry) * 0.9 + 0.5))
                c = mix(grad[0], grad[1], min(1, max(0, (v+1)/2))) if grad else col
                put(x, y, c, aa)

def circle(cx, cy, r, col, a=1.0, grad=None):
    ellipse(cx, cy, r, r, col, a, 0.0, grad)

def rrect(x0, y0, x1, y1, rad, col, a=1.0, grad=None):
    bx0, by0, bx1, by1 = bbox(x0-2, y0-2, x1+2, y1+2)
    for y in range(by0, by1+1):
        for x in range(bx0, bx1+1):
            qx = max(x0+rad-x, 0, x-(x1-rad))
            qy = max(y0+rad-y, 0, y-(y1-rad))
            d = math.hypot(qx, qy) - rad
            if x0 <= x <= x1 and y0 <= y <= y1:
                d = min(d, -min(x-x0, x1-x, y-y0, y1-y))
            if d < 1.5:
                c = mix(grad[0], grad[1], (y-y0)/max(1, y1-y0)) if grad else col
                put(x, y, c, a * min(1.0, max(0.0, 0.5-d)))

def poly(pts, col, a=1.0, grad=None):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0, x1, y1 = bbox(min(xs)-1, min(ys)-1, max(xs)+1, max(ys)+1)
    n = len(pts)
    for y in range(y0, y1+1):
        for x in range(x0, x1+1):
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > y) != (yj > y) and x < (xj-xi)*(y-yi)/(yj-yi) + xi:
                    inside = not inside
                j = i
            if inside:
                c = mix(grad[0], grad[1], (y-min(ys))/max(1, max(ys)-min(ys))) if grad else col
                put(x, y, c, a)

def line(x0, y0, x1, y1, wdt, col, a=1.0, cap=True):
    r = wdt/2 + 2
    bx0, by0, bx1, by1 = bbox(min(x0,x1)-r, min(y0,y1)-r, max(x0,x1)+r, max(y0,y1)+r)
    dx, dy = x1-x0, y1-y0
    L2 = dx*dx + dy*dy or 1
    for y in range(by0, by1+1):
        for x in range(bx0, bx1+1):
            t = max(0.0, min(1.0, ((x-x0)*dx + (y-y0)*dy)/L2)) if cap else ((x-x0)*dx + (y-y0)*dy)/L2
            d = math.hypot(x-(x0+t*dx), y-(y0+t*dy))
            if d < wdt/2 + 1.5:
                put(x, y, col, a * min(1.0, max(0.0, wdt/2 + 0.5 - d)))

def curve(pts, wdt, col, a=1.0, taper=0.0):
    """Quadratic-bezier-ish smooth path through control points (Catmull-Rom)."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    total = len(P) - 3
    for s in range(total):
        p0, p1, p2, p3 = P[s], P[s+1], P[s+2], P[s+3]
        steps = 26
        prev = None
        for i in range(steps+1):
            t = i/steps; t2, t3 = t*t, t*t*t
            x = 0.5*((2*p1[0]) + (-p0[0]+p2[0])*t + (2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2 + (-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y = 0.5*((2*p1[1]) + (-p0[1]+p2[1])*t + (2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2 + (-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            gt = (s + t) / total
            w = wdt * (1 - taper*gt)
            if prev:
                line(prev[0], prev[1], x, y, max(1.2, w), col, a)
            prev = (x, y)

def ring(cx, cy, rx, ry, wdt, col, a=1.0, a0=0.0, a1=math.tau):
    steps = 96; prev = None
    for i in range(steps+1):
        t = a0 + (a1-a0)*i/steps
        p = (cx + rx*math.cos(t), cy + ry*math.sin(t))
        if prev: line(prev[0], prev[1], p[0], p[1], wdt, col, a)
        prev = p

def heart(cx, cy, s, col, a=1.0, skew=0.0, lopsided=0.0, squash=1.0, xs=1.0):
    """Parametric heart; lopsided fattens the left lobe, skew leans the tip."""
    pts = []
    for i in range(90):
        t = math.tau * i / 90
        x = 16 * math.sin(t)**3
        y = 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)
        if x < 0: x *= (1 + lopsided); y += lopsided * 3.0
        else: x *= (1 - lopsided*0.55)
        pts.append((cx + (x*xs + skew*(12-y)*0.4) * s, cy - y * s * squash))
    poly(pts, col, a)
    return pts

# ---------- palette ----------
CREAM=(255,243,220); PAPER=(252,231,196); PEACH=(247,197,145); WALL=(244,205,160)
WOOD=(146,92,54); WOOD_D=(106,62,36); WOOD_L=(186,128,78)
BROWN=(122,79,48); BROWN_D=(82,50,30); BROWN_L=(168,116,72); TAN=(222,184,135)
FACE=(255,238,205); INK=(46,30,22); ORANGE=(240,145,52)
TEAL=(63,128,120); TEAL_D=(43,94,90); SAGE=(150,184,150)
RED=(190,74,52); RED_D=(146,48,36); COFFEE=(96,52,28); COFFEE_L=(150,92,48)
MILK=(255,250,238); STEEL=(196,205,212); STEEL_D=(120,134,146); GOLD=(250,196,84)

# ---------- background: dawn cafe ----------
for y in range(H):
    t = y / H
    c = mix((255,226,178), (238,176,122), t) if t < 0.78 else mix((238,176,122), (190,120,74), (t-0.78)/0.22)
    row = bytes((clamp(c[0]), clamp(c[1]), clamp(c[2]))) * W
    px[y*W*3:(y+1)*W*3] = row
# soft morning glow
for r, a in [(520,0.10),(400,0.12),(290,0.14)]:
    circle(300, 250, r, (255,240,200), a)
# arched window, left
rrect(56, 92, 392, 560, 150, (255,214,150))
rrect(78, 114, 370, 538, 132, None, grad=((255,236,190),(255,183,128)))
circle(292, 238, 58, (255,214,110), 0.95)
circle(292, 238, 78, (255,220,140), 0.35)
ellipse(210, 462, 128, 56, (214,140,96), 0.5)
ellipse(300, 492, 104, 46, (190,116,80), 0.45)
for x in (150, 224, 298):
    line(x, 130, x, 538, 10, (160,102,62), 0.85)
line(78, 330, 370, 330, 10, (160,102,62), 0.85)
# shelf with cups, right
rrect(700, 196, 972, 216, 8, WOOD_D)
rrect(700, 330, 972, 350, 8, WOOD_D)
for i, (cx, col) in enumerate([(748,RED),(818,TEAL),(888,GOLD),(946,SAGE)]):
    rrect(cx-26, 148, cx+26, 196, 9, col)
    ring(cx+34, 172, 13, 16, 7, col)
for cx, col in [(752,TEAL),(828,RED),(904,CREAM)]:
    rrect(cx-24, 284, cx+24, 330, 8, col)
    ring(cx+31, 307, 12, 14, 6, col)
# jars
for cx in (770, 856, 940):
    rrect(cx-30, 392, cx+30, 478, 12, (255,244,224), 0.75)
    rrect(cx-32, 380, cx+32, 400, 8, WOOD)
    for k in range(7):
        ellipse(cx-16+(k%3)*16, 428+(k//3)*20, 8, 11, COFFEE, 0.9, rot=0.5)
# hanging lamps
for cx, cy in [(560, 120), (880, 84)]:
    line(cx, 0, cx, cy, 6, WOOD_D)
    poly([(cx-52, cy+52), (cx+52, cy+52), (cx+22, cy), (cx-22, cy)], TEAL_D)
    circle(cx, cy+62, 17, (255,226,150))
    circle(cx, cy+62, 44, (255,226,150), 0.22)
# bunting
curve([(410, 70), (560, 118), (720, 86), (900, 128), (1010, 84)], 5, WOOD_D, 0.8)
for i, (bx, by, col) in enumerate([(470,96,RED),(545,108,GOLD),(620,100,TEAL),(700,92,RED),
                                    (790,104,GOLD),(870,116,TEAL),(945,108,RED)]):
    poly([(bx-24, by), (bx+24, by+4), (bx, by+46)], col, 0.95)

# ---------- counter ----------
poly([(0, 812), (1024, 772), (1024, 1024), (0, 1024)], None, grad=(WOOD_L, WOOD_D))
line(0, 812, 1024, 772, 14, (214,156,96))
for i in range(6):
    y = 858 + i*30
    curve([(0, y), (340, y-12), (700, y-22), (1024, y-30)], 4, WOOD_D, 0.35)
ellipse(430, 838, 250, 34, (60,34,18), 0.30)     # owl shadow
ellipse(735, 952, 230, 36, (60,34,18), 0.35)     # mug shadow

# ---------- owl body ----------
OX, OY = 408, 545
# ruffled tail / side feathers behind body
for ang, ln in [(-2.5,120),(-2.9,105),(2.5,120),(2.9,105)]:
    ex, ey = OX+math.cos(ang)*235, OY+math.sin(ang)*235
    poly([(OX+math.cos(ang-0.16)*190, OY+math.sin(ang-0.16)*190),
          (ex, ey), (OX+math.cos(ang+0.16)*190, OY+math.sin(ang+0.16)*190)], BROWN_D)
ellipse(OX, OY, 238, 292, BROWN, grad=(BROWN_L, BROWN_D))
# feather scallops on body sides
for row in range(5):
    for col_i in range(7):
        fx = OX - 196 + col_i*64 + (32 if row % 2 else 0)
        fy = OY - 150 + row*76
        if ((fx-OX)/225)**2 + ((fy-OY)/280)**2 < 0.92:
            ring(fx, fy, 34, 30, 7, BROWN_D, 0.28, math.pi*0.08, math.pi*0.92)
# belly
ellipse(OX, OY+118, 158, 178, TAN, grad=((240,210,160), (205,160,105)))
for row in range(4):
    for col_i in range(4):
        fx = OX - 96 + col_i*64 + (30 if row % 2 else 0)
        fy = OY + 30 + row*66
        ring(fx, fy, 30, 26, 6, (176,128,78), 0.5, math.pi*0.1, math.pi*0.9)

# ear tufts, ruffled (one flopped over, sleepy)
poly([(OX-198, OY-205), (OX-238, OY-322), (OX-150, OY-278), (OX-182, OY-312), (OX-104, OY-256)], BROWN_D)
poly([(OX+198, OY-205), (OX+262, OY-282), (OX+188, OY-254), (OX+238, OY-226), (OX+120, OY-256)], BROWN_D)
poly([(OX-196, OY-232), (OX-228, OY-318), (OX-150, OY-272)], BROWN_L)
# stray head feathers sticking up
curve([(OX-40, OY-282), (OX-52, OY-326), (OX-20, OY-340)], 12, BROWN_D)
curve([(OX+18, OY-288), (OX+28, OY-332), (OX+64, OY-336)], 12, BROWN_D)
curve([(OX+72, OY-272), (OX+108, OY-308), (OX+138, OY-296)], 11, BROWN_D)

# face discs
ellipse(OX-96, OY-128, 112, 122, FACE, grad=((255,246,222), (244,214,168)))
ellipse(OX+96, OY-128, 112, 122, FACE, grad=((255,246,222), (244,214,168)))
ring(OX-96, OY-128, 112, 122, 7, (206,158,102), 0.55)
ring(OX+96, OY-128, 112, 122, 7, (206,158,102), 0.55)
# blush
ellipse(OX-168, OY-52, 40, 24, (244,150,120), 0.55, rot=-0.3)
ellipse(OX+168, OY-52, 40, 24, (244,150,120), 0.55, rot=0.3)

# eyes: left half-shut (heavy lid), right droopy, glancing down at the mug
EXL, EXR, EY = OX-96, OX+96, OY-140
circle(EXL, EY, 52, INK)
circle(EXR, EY, 52, INK)
circle(EXR+16, EY+18, 10, (255,255,255), 0.95)   # pupil glint toward mug
circle(EXR-14, EY-16, 8, (255,255,255), 0.8)
# heavy lids
ellipse(EXL, EY-24, 58, 44, (196,142,92))
ellipse(EXR, EY-40, 58, 34, (196,142,92))
curve([(EXL-54, EY+8), (EXL, EY+26), (EXL+54, EY+8)], 11, BROWN_D)   # left lid line, nearly closed
curve([(EXR-54, EY-14), (EXR, EY+4), (EXR+54, EY-14)], 11, BROWN_D)  # right lid line
# eyelashes, droopy
for sx, ex in [(-1, EXL), (1, EXR)]:
    for k in range(3):
        lx = ex + sx*(30+k*14)
        line(lx, EY+2+k*2, lx+sx*16, EY+20+k*4, 7, INK)
# sleepy brows raised in concentration
curve([(EXL-58, EY-92), (EXL-6, EY-112), (EXL+48, EY-96)], 13, BROWN_D)
curve([(EXR-48, EY-100), (EXR+8, EY-118), (EXR+58, EY-92)], 13, BROWN_D)
# beak, small and earnest, tongue tip of concentration
poly([(OX-34, OY-88), (OX+34, OY-88), (OX, OY-34)], ORANGE, grad=((250,176,84),(226,116,40)))
line(OX-34, OY-88, OX+34, OY-88, 7, (190,92,32))
ellipse(OX+16, OY-30, 15, 10, (244,140,150), 0.95, rot=0.5)

# ---------- apron ----------
poly([(OX-150, OY+6), (OX+150, OY+6), (OX+178, OY+292), (OX-178, OY+292)], TEAL, grad=((86,156,146), TEAL_D))
line(OX-148, OY+8, OX-122, OY-34, 22, TEAL_D)
line(OX+148, OY+8, OX+122, OY-34, 22, TEAL_D)
line(OX-150, OY+6, OX+150, OY+6, 12, TEAL_D)
# apron stitching + pocket with spoon
for i in range(9):
    x = OX-140 + i*35
    line(x, OY+28, x+16, OY+28, 5, CREAM, 0.8)
rrect(OX-84, OY+150, OX+30, OY+252, 16, TEAL_D)
rrect(OX-84, OY+150, OX+30, OY+182, 14, (86,156,146))
line(OX-52, OY+150, OX-66, OY+96, 10, STEEL_D)
ellipse(OX-68, OY+84, 16, 22, STEEL)
heart(OX+92, OY+200, 2.4, GOLD, 0.95, skew=0.35, lopsided=0.3)  # crooked patch, foreshadowing
# waist ties
curve([(OX-168, OY+120), (OX-238, OY+150), (OX-252, OY+214)], 16, TEAL_D)
curve([(OX+168, OY+120), (OX+232, OY+142), (OX+240, OY+196)], 16, TEAL_D)

# left wing resting on counter, holding a cloth
ellipse(OX-232, OY+150, 62, 148, BROWN, rot=0.42, grad=(BROWN_L, BROWN_D))
for k in range(4):
    curve([(OX-258+k*22, OY+196), (OX-272+k*22, OY+262), (OX-252+k*20, OY+292)], 7, BROWN_D, 0.6)
rrect(OX-300, OY+268, OX-196, OY+322, 14, CREAM)
for i in range(4):
    line(OX-292+i*26, OY+272, OX-292+i*26, OY+318, 7, RED, 0.75)
# feet peeking at counter edge
for fx in ():
    for t in (-26, 0, 26):
        ellipse(fx+t, 846, 17, 12, ORANGE)

# ---------- pouring wing + steel pitcher ----------
curve([(OX+190, OY+40), (OX+300, OY-6), (618, 470)], 92, BROWN)
curve([(OX+196, OY+62), (OX+300, OY+18), (612, 492)], 60, BROWN_L, 0.55)
for k in range(3):
    curve([(560+k*26, 452+k*10), (596+k*24, 486+k*8), (618+k*18, 508)], 7, BROWN_D, 0.55)
# pitcher, tilted toward mug
PX, PY = 672, 452
poly([(PX-78, PY-66), (PX+66, PY-96), (PX+96, PY+58), (PX-38, PY+92)], STEEL, grad=((226,234,240), STEEL_D))
poly([(PX-78, PY-66), (PX+66, PY-96), (PX+78, PY-30), (PX-62, PY-6)], (240,246,250))
ellipse(PX-4, PY-82, 76, 24, (250,252,254), rot=-0.18)
ellipse(PX-4, PY-82, 62, 17, MILK, rot=-0.18)
poly([(PX+66, PY-96), (PX+128, PY-72), (PX+74, PY-38)], STEEL_D)     # spout
curve([(PX-72, PY-40), (PX-128, PY+6), (PX-44, PY+66)], 17, STEEL_D) # handle
line(PX-40, PY-52, PX+18, PY+74, 15, (255,255,255), 0.55)            # highlight
ellipse(632, 500, 44, 34, BROWN, rot=-0.5)                            # wingtip gripping
for k in range(3):
    line(612+k*20, 522, 624+k*20, 548, 9, BROWN_D)

# milk stream, wobbling (sleepy aim)
curve([(798, 392), (772, 500), (756, 610), (742, 712)], 17, MILK)
curve([(798, 392), (778, 500), (764, 610), (750, 700)], 7, (255,255,255))
circle(742, 718, 15, MILK)
circle(712, 700, 8, MILK, 0.9); circle(776, 694, 7, MILK, 0.9)

# ---------- the mug (foreground, hero) ----------
MX, MY = 728, 842
ring(MX+196, MY-6, 62, 84, 34, RED_D)                       # handle
ring(MX+196, MY-6, 62, 84, 20, RED)
poly([(MX-196, MY-108), (MX+196, MY-108), (MX+168, MY+118), (MX-168, MY+118)], RED, grad=((216,96,66), RED_D))
ellipse(MX, MY+118, 168, 26, RED_D)
line(MX-186, MY-40, MX-168, MY+96, 20, (255,190,160), 0.5)  # glaze highlight
# little painted stars on mug
for sx, sy in [(-120, 30), (-52, 66), (30, 44), (104, 72), (140, 6)]:
    for ang in (0, math.pi/2):
        line(MX+sx-13*math.cos(ang), MY+sy-13*math.sin(ang),
             MX+sx+13*math.cos(ang), MY+sy+13*math.sin(ang), 7, GOLD, 0.9)
    circle(MX+sx, MY+sy, 6, GOLD)
# coffee surface
ellipse(MX, MY-108, 196, 56, (255,240,220))
ellipse(MX, MY-108, 182, 48, COFFEE, grad=(COFFEE_L, COFFEE))
ellipse(MX-70, MY-122, 84, 20, (196,132,78), 0.55, rot=-0.08)
# THE crooked heart: one huge lobe, one tiny, tip leaning hard, a drip escaping
heart(MX-18, MY-106, 3.35, MILK, 1.0, skew=0.62, lopsided=0.48, squash=1.0, xs=0.66)
heart(MX-18, MY-106, 2.5, (255,244,224), 0.9, skew=0.62, lopsided=0.48, squash=1.0, xs=0.66)
curve([(MX+26, MY-72), (MX+82, MY-70), (MX+124, MY-88)], 9, MILK, 0.95)  # runaway drip
circle(MX+134, MY-98, 9, MILK)
circle(MX-118, MY-96, 8, MILK, 0.85); circle(MX-140, MY-110, 6, MILK, 0.7)

# saucer + croissant, left foreground
ellipse(196, 934, 150, 34, (255,244,224))
ellipse(196, 926, 128, 28, (240,220,190))
for i, (cx, cy, r) in enumerate([(128, 900, 40), (176, 884, 48), (228, 888, 44), (268, 906, 34)]):
    circle(cx, cy, r, (216,150,78), grad=((240,186,110), (190,118,52)))
    ring(cx, cy, r-8, r-10, 6, (160,96,44), 0.6, math.pi*1.05, math.pi*1.75)
# scattered beans
for bx, by, rot in [(470, 936, .4), (516, 962, 1.2), (430, 972, .9), (900, 970, .3), (946, 936, 1.0)]:
    ellipse(bx, by, 15, 20, COFFEE, rot=rot)
    curve([(bx-8*math.cos(rot), by-14*math.sin(rot)), (bx, by), (bx+8*math.cos(rot), by+14*math.sin(rot))], 5, (60,34,18))

# steam curls from mug
for sx, ph in [(MX-92, 0), (MX+8, 2.1), (MX+104, 4.0)]:
    pts = [(sx + 26*math.sin(ph + i*1.15), MY-168 - i*44) for i in range(5)]
    curve(pts, 9, (255,252,246), 0.38, taper=0.55)
# sleepy Zzz drifting from head
def zee(cx, cy, s, col, a):
    line(cx-s, cy-s, cx+s, cy-s, s*0.42, col, a)
    line(cx+s, cy-s, cx-s, cy+s, s*0.42, col, a)
    line(cx-s, cy+s, cx+s, cy+s, s*0.42, col, a)
zee(OX-262, OY-318, 22, TEAL_D, 0.9)
zee(OX-316, OY-388, 30, TEAL_D, 0.72)
zee(OX-360, OY-462, 38, TEAL_D, 0.5)
# sparkles of pride near heart
for sx, sy, s in [(MX-228, MY-176, 20), (MX+232, MY-150, 16), (MX+196, MY-238, 13)]:
    line(sx-s, sy, sx+s, sy, 8, GOLD); line(sx, sy-s, sx, sy+s, 8, GOLD)
    circle(sx, sy, 7, (255,236,170))

# vignette
for y in range(H):
    dy = y - 500
    edge = int(math.sqrt(max(0, 547*547 - dy*dy))) if abs(dy) < 547 else 0
    for x in list(range(0, max(0, 512-edge), 4)) + list(range(min(W, 512+edge), W, 4)):
        d = math.hypot(x-512, dy) / 760
        a = min(0.30, (d-0.72)*0.55)
        for k in range(4):
            put(x+k, y, (90, 48, 26), a)

def write_png(path):
    raw = b''.join(b'\x00' + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)

if __name__ == '__main__':
    write_png('/output/entry.png')
