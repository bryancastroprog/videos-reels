"""Reel 11 - Cluster urbano (Build and Create Studio)
usage: reel11.py OUT.mp4 [--audio voice.wav --words words.json] | --preview t1,t2,..."""
import sys, math, json, subprocess
sys.path.insert(0, "/home/user/work"); sys.path.insert(0, "/home/user/work/r11")
from base10 import *
from icons import ic_cart, ic_health, ic_edu, ic_shop, ic_fun, ic_work

DUR = 38.0
SCRIPT = [
    (0.0, 1.9, "¡Ojo acá, desarrolladores!"),
    (2.2, 6.0, "El próximo gran proyecto no va a ser un edificio. Va a ser una zona."),
    (6.3, 11.0, "Las personas ya no quieren pasar horas en el tráfico para trabajar, estudiar o comprar. Quieren todo cerca."),
    (11.3, 17.6, "Eso es un cluster urbano: vivienda, trabajo, comercio y servicios concentrados en una misma zona, conectados a pie."),
    (17.9, 25.6, "Y aquí está la oportunidad: el desarrollador que piensa en la zona, y no solo en su terreno, diseña plantas bajas activas, usos mixtos y conexión con la calle."),
    (25.9, 29.6, "Su proyecto no solo se vende. Hace que toda la zona valga más."),
    (29.9, 34.2, "Como arquitecto, te recomiendo: antes de diseñar tu edificio, entiende la zona que lo rodea."),
    (34.6, 36.2, "Build and Create Studio."),
]
KEY = {"zona", "proyecto", "edificio", "tráfico", "cerca", "cluster", "urbano", "vivienda", "trabajo", "comercio", "servicios", "pie",
       "oportunidad", "plantas", "activas", "usos", "mixtos", "calle", "valga", "más", "arquitecto", "entiende", "rodea"}
args = sys.argv[1:]
WORDS = script_words(SCRIPT)
if "--words" in args:
    WORDS = json.load(open(args[args.index("--words") + 1])); DUR = round(WORDS[-1]["e"] + 2.0, 2)
def norm(s): return s.strip("¡!¿?.,:").lower()
def wt(word, nth=1, default=None):
    k = 0
    for w in WORDS:
        if norm(w["t"]).startswith(word):
            k += 1
            if k == nth: return w["s"]
    return default
MOUTH = Mouth([(s, e) for s, e, _ in SCRIPT])
if "--audio" in args: MOUTH.load(args[args.index("--audio") + 1])

T_EL = wt("el", 1, 2.2); T_ZONA = wt("zona", 1, 5.4); T_LAS = wt("las", 1, 6.3); T_CERCA = wt("cerca", 1, 10.4)
T_ESO = wt("eso", 1, 11.3); T_VIV = wt("vivienda", 1, 13.4); T_TRAB = wt("trabajo", 1, 14.0); T_COM = wt("comercio", 1, 14.6)
T_SERV = wt("servicios", 1, 15.3); T_PIE = wt("pie", 1, 17.2)
T_Y = wt("aquí", 1, 18.1) - 0.15; T_PLANT = wt("plantas", 1, 23.0); T_USOS = wt("usos", 1, 24.0); T_CONEX = wt("conexi", 1, 24.6)
T_SU = wt("proyecto", 2, 26.1) - 0.2; T_TODA = wt("toda", 1, 28.2); T_COMO = wt("como", 1, 29.9); T_ENT = wt("entiende", 1, 32.6)
T_BUILD = wt("build", 1, 34.6)
END_VOICE = WORDS[-1]["e"]
WINK = min(DUR - 1.4, END_VOICE + 0.6)
SUBS = Subs(WORDS, KEY, window=(T_EL - 0.05, T_BUILD - 0.1))
SCENES = [(0.0, T_EL, "hook"), (T_EL - 0.15, T_LAS, "zone"), (T_LAS, T_ESO, "traffic"), (T_ESO, T_Y, "cluster"),
          (T_Y, T_SU, "section"), (T_SU, T_COMO, "value"), (T_COMO, T_BUILD, "city"), (T_BUILD, DUR, "outro")]
TITLES = {"zone": "PENSAR EN ZONA", "traffic": "EL TRÁFICO", "cluster": "CLUSTER URBANO", "section": "LA OPORTUNIDAD",
          "value": "VALOR DE ZONA", "city": "ENTIENDE LA ZONA"}

# ================================================================ drawing kit (architectural)
LINE = INK
def trim_paint(c, a, w, k):
    p = P(c, a, stroke=w)
    if k < 1: p.setPathEffect(skia.TrimPathEffect.Make(0, max(0.0001, k)))
    return p
def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

class Cam:
    def __init__(self, S, fx=0, fy=0, cx=W / 2, cy=730):
        self.S, self.cx, self.cy = S, cx, cy
        self.fX, self.fY = (fx - fy) * 0.866, (fx + fy) * 0.5
    def __call__(self, x, y, z=0):
        X = (x - y) * 0.866; Y = (x + y) * 0.5 - z
        return self.cx + (X - self.fX) * self.S, self.cy + (Y - self.fY) * self.S

USE = {
    "house": ((246, 240, 230), NAVY, NAVY2, (255, 214, 140)),
    "office": ((232, 238, 246), (120, 142, 174), (98, 118, 150), (214, 232, 246)),
    "shop": ((240, 232, 214), GOLD, (196, 146, 66), (255, 240, 205)),
    "service": ((252, 252, 252), (226, 232, 236), (200, 208, 214), (150, 205, 230)),
}
def shadow(cv, c, b, a):
    x, y, w, d, h = b["x"], b["y"], b["w"], b["d"], b["h"] * b.get("g", 1) + b.get("z0", 0)
    if h <= 1 or a <= 0: return
    dx, dy = 0.55 * h, -0.30 * h
    fp = [(x, y), (x + w, y), (x + w, y + d), (x, y + d)]
    pts = [c(px, py) for px, py in fp] + [c(px + dx, py + dy) for px, py in fp]
    cv.drawPath(path(hull([(round(p[0], 2), round(p[1], 2)) for p in pts])), P(INK, 0.10 * a))

def box(cv, c, b, a, kline=1.0, kfill=1.0, gold_edge=0.0):
    """axonometric box: traced edges first (kline), then volume (kfill)"""
    x, y, w, d, z0 = b["x"], b["y"], b["w"], b["d"], b.get("z0", 0)
    h = b["h"] * b.get("g", 1)
    if a <= 0 or h <= 0.5: return
    top, left, right, win = USE[b["use"]]
    top = b.get("top", top)
    L = [c(x, y + d, z0), c(x + w, y + d, z0), c(x + w, y + d, z0 + h), c(x, y + d, z0 + h)]
    R = [c(x + w, y, z0), c(x + w, y + d, z0), c(x + w, y + d, z0 + h), c(x + w, y, z0 + h)]
    T = [c(x, y, z0 + h), c(x + w, y, z0 + h), c(x + w, y + d, z0 + h), c(x, y + d, z0 + h)]
    if kfill > 0:
        for f, cc in ((L, left), (R, right), (T, top)): cv.drawPath(path(f), P(cc, a * kfill))
        # windows / storefronts
        S = c.S
        if b["use"] in ("house", "office") and h > 30:
            step = 34 if b["use"] == "house" else 26
            for r in range(int((h - 14) / step)):
                z = z0 + 10 + r * step
                for k in range(int((w - 8) / 30)):
                    q = [c(x + 8 + k * 30, y + d, z), c(x + 24 + k * 30, y + d, z), c(x + 24 + k * 30, y + d, z + step * 0.5), c(x + 8 + k * 30, y + d, z + step * 0.5)]
                    cv.drawPath(path(q), P(win, 0.9 * a * kfill))
                for k in range(int((d - 8) / 30)):
                    q = [c(x + w, y + 8 + k * 30, z), c(x + w, y + 24 + k * 30, z), c(x + w, y + 24 + k * 30, z + step * 0.5), c(x + w, y + 8 + k * 30, z + step * 0.5)]
                    cv.drawPath(path(q), P(win, 0.55 * a * kfill))
        elif b["use"] in ("shop", "service"):
            for k in range(int((w - 8) / 40)):
                q = [c(x + 8 + k * 40, y + d, z0 + 6), c(x + 36 + k * 40, y + d, z0 + 6), c(x + 36 + k * 40, y + d, z0 + h * 0.75), c(x + 8 + k * 40, y + d, z0 + h * 0.75)]
                cv.drawPath(path(q), P(win, 0.95 * a * kfill))
    # line work: silhouette + visible edges
    if kline > 0:
        pth = skia.Path()
        for f in (L, R, T):
            pth.addPath(path(f))
        lw = max(1.2, 2.2 * c.S)
        cv.drawPath(pth, trim_paint(INK, a * (0.85 - 0.5 * kfill), lw, kline))
        if kfill > 0: cv.drawPath(pth, P(INK, 0.30 * a * kfill, stroke=lw * 0.8))
    if gold_edge > 0:
        pth = skia.Path(); [pth.addPath(path(f)) for f in (L, R, T)]
        cv.drawPath(pth, P(GOLD, gold_edge * a, stroke=max(2, 4 * c.S)))

def plot(cv, c, x, y, w, d, a, k=1.0, fill=(240, 236, 226), hatch=False, gold=0.0):
    q = [c(x, y), c(x + w, y), c(x + w, y + d), c(x, y + d)]
    if a <= 0: return
    cv.drawPath(path(q), P(mixc(fill, (246, 222, 170), gold), a * min(1, k * 1.5)))
    if hatch:
        hp = P(INK, 0.10 * a, stroke=1)
        for i in range(0, int(w + d), 24):
            p0 = (x + min(i, w), y + max(0, i - w)); p1 = (x + max(0, i - d), y + min(i, d))
            cv.drawLine(*c(*p0), *c(*p1), hp)
    cv.drawPath(path(q), trim_paint(INK, 0.55 * a, max(1.0, 1.6 * c.S), k))

def tree(cv, c, x, y, r, a):
    px, py = c(x, y); r *= c.S / 0.62
    cv.drawOval(skia.Rect.MakeXYWH(px - r * 0.9, py - r * 0.35, r * 1.8, r * 0.7), P(INK, 0.10 * a))
    cv.drawLine(px, py, px, py - r * 0.9, P((120, 95, 70), a, stroke=max(2, r * 0.22)))
    cv.drawCircle(px, py - r * 1.25, r, P((96, 158, 98), a)); cv.drawCircle(px - r * 0.3, py - r * 1.5, r * 0.45, P((134, 190, 124), 0.85 * a))

def badge(cv, x, y, ic, a, sc=0.6):
    if a <= 0: return
    k = back(min(1, a)) if a < 1 else 1
    cv.drawLine(x, y + 32, x, y + 64, P(GOLD, a, stroke=3))
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    cv.drawCircle(0, 0, 36, P(WHITE, a)); cv.drawCircle(0, 0, 36, P(GOLD, a, stroke=5))
    cv.save(); cv.scale(sc, sc); ic(cv, 0, 0, a, INK); cv.restore(); cv.restore()

def tag(cv, name, ax, ay, lx, ly, k, fill=INK, fg=WHITE):
    if k <= 0: return
    cv.drawLine(ax, ay, lx, ly, P(INK, 0.55 * k, stroke=2.5)); cv.drawCircle(ax, ay, 6, P(GOLD, k))
    w_ = tw(name, I_XB, 21, 0.08) + 34
    rrect(cv, lx - w_ / 2, ly - 30, w_, 44, 22, P(fill, 0.92 * k)); text(cv, name, lx, ly, I_XB, 21, fg, k, "c", track=0.08)

def chip(cv, s, y, k, fill=GOLD, fg=INK):
    if k <= 0: return
    w_ = tw(s, I_XB, 26, 0.05) + 60
    rrect(cv, W / 2 - w_ / 2, y + (1 - k) * 10, w_, 58, 29, P(fill, k)); text(cv, s, W / 2, y + 39 + (1 - k) * 10, I_XB, 26, fg, k, "c", track=0.05)

# ================================================================ the district (5x5 blocks, inner 3x3 = cluster)
PITCH, BS = 260, 200
def borg(i, j): return i * PITCH - BS / 2, j * PITCH - BS / 2
def B(i, j, dx, dy, w, d, h, use, grp, icon=None, z0=0):
    ox, oy = borg(i, j); return dict(x=ox + dx, y=oy + dy, w=w, d=d, h=h, use=use, grp=grp, icon=icon, z0=z0, blk=(i, j))
PROJECT = [B(0, 0, 0, 0, 200, 200, 34, "shop", "proj"), B(0, 0, 20, 20, 90, 80, 230, "house", "proj", z0=34),
           B(0, 0, 120, 30, 70, 150, 150, "office", "proj", z0=34)]
INNER = [
    B(-1, -1, 10, 10, 80, 80, 190, "house", "viv"), B(-1, -1, 110, 100, 80, 90, 150, "house", "viv"),
    B(0, -1, 10, 20, 110, 90, 170, "office", "trab", ic_work), B(0, -1, 135, 110, 60, 80, 120, "office", "trab"),
    B(1, -1, 10, 10, 90, 90, 200, "house", "viv"), B(1, -1, 0, 120, 200, 80, 34, "shop", "com", ic_shop),
    B(-1, 0, 10, 10, 180, 70, 46, "service", "serv", ic_edu), B(-1, 0, 30, 110, 90, 80, 160, "house", "viv"),
    B(1, 0, 10, 10, 100, 100, 180, "office", "trab"), B(1, 0, 120, 110, 75, 80, 64, "service", "serv", ic_health),
    B(-1, 1, 120, 10, 70, 60, 30, "shop", "com", ic_fun),
    B(0, 1, 10, 10, 180, 80, 36, "shop", "com", ic_cart), B(0, 1, 40, 110, 90, 80, 140, "house", "viv"),
    B(1, 1, 10, 10, 80, 80, 210, "house", "viv"), B(1, 1, 110, 110, 85, 85, 170, "house", "viv"),
]
PARK = (-1, 1)
import random
_r = random.Random(11); OUTER = []
for i in range(-2, 3):
    for j in range(-2, 3):
        if max(abs(i), abs(j)) < 2: continue
        n = _r.choice([2, 2, 3])
        for k in range(n):
            w = _r.choice([70, 80, 90]); d = _r.choice([70, 80, 90])
            x = 10 + (k % 2) * 105; y = 10 + (k // 2) * 105 + (k % 2) * 10
            use = _r.choice(["house", "house", "office", "shop"])
            h = _r.choice([90, 120, 150, 180]) if use != "shop" else 34
            OUTER.append(B(i, j, x, y, min(w, 190 - x), min(d, 190 - y), h, use, "out"))
def depth(b): return (b["x"] + b["w"] / 2) + (b["y"] + b["d"] / 2) + b.get("z0", 0) * 0.01

def draw_district(cv, c, t, a, show_inner_plots, grow_inner, build_outer, gold_value=0.0, outer_plots=0.0, walk=0.0, ring=0.0, proj_k=(1, 1), proj_gold=0.0, badges=0.0):
    # ground + streets
    if outer_plots > 0:
        for i in range(-2, 3):
            for j in range(-2, 3):
                if max(abs(i), abs(j)) < 2: continue
                dist = math.hypot(i, j)
                ox, oy = borg(i, j); kk = clamp(outer_plots * 2.2 - (dist - 2) * 0.6)
                plot(cv, c, ox, oy, BS, BS, a * kk, kk, gold=gold_value * clamp(build_outer * 2.4 - (dist - 2)))
    for i in range(-1, 2):
        for j in range(-1, 2):
            ox, oy = borg(i, j); kk = 1.0 if (i, j) == (0, 0) else clamp(show_inner_plots * 2.0 - (abs(i) + abs(j)) * 0.35)
            if kk <= 0: continue
            fill = (170, 212, 156) if (i, j) == PARK else (240, 236, 226)
            plot(cv, c, ox, oy, BS, BS, a * kk, kk, fill=fill, hatch=(i, j) != (0, 0) and (i, j) != PARK, gold=gold_value)
    # buildings sorted back-to-front
    items = []
    for b in PROJECT:
        items.append((b, proj_k[0], proj_k[1], proj_gold))
    for b in INNER:
        g = grow_inner.get(b["grp"], 0)
        if g > 0: items.append((dict(b, g=ease_io(g)), 1.0, clamp(g * 1.6 - 0.25), 0))
    for b in OUTER:
        dist = math.hypot(*b["blk"]); g = clamp(build_outer * 2.4 - (dist - 2) - (b["x"] % 7) * 0.02)
        if g > 0: items.append((dict(b, g=ease_io(g)), 1.0, clamp(g * 1.6 - 0.2), 0))
    for b, kl, kf, ge in items: shadow(cv, c, b, a * kf)
    # park trees (behind/in front handled roughly by drawing before buildings in front blocks)
    pk = grow_inner.get("com", 0)
    if pk > 0:
        ox, oy = borg(*PARK)
        for k, (tx, ty) in enumerate([(30, 30), (80, 60), (40, 110), (90, 150), (150, 120), (30, 170), (160, 175)]):
            tree(cv, c, ox + tx, oy + ty, 15, a * clamp(pk * 3 - k * 0.2))
    for b, kl, kf, ge in sorted(items, key=lambda it: depth(it[0])):
        box(cv, c, b, a, kl, kf, ge)
    # walking routes + people
    if walk > 0:
        dp = P(GOLD, a * walk, stroke=max(2, 4 * c.S)); dp.setPathEffect(skia.DashPathEffect.Make([10, 9], -t * 40))
        for v in (-130, 130):
            cv.drawLine(*c(-390, v), *c(390, v), dp); cv.drawLine(*c(v, -390), *c(v, 390), dp)
        for n in range(26):
            ph = (t * 0.07 + n * 0.173) % 1.0; v = (-130, 130)[n % 2]; s_ = -390 + ph * 780 * (1 if n % 3 else -1) % 780
            px, py = c(s_, v + (n % 3 - 1) * 6) if n % 4 < 2 else c(v + (n % 3 - 1) * 6, s_)
            r = max(3, 6 * c.S / 0.62)
            cv.drawCircle(px, py - r * 1.4, r, P(GOLD if n % 3 == 0 else INK, a * walk)); cv.drawCircle(px, py - r * 2.8, r * 0.7, P(SKIN_S, a * walk))
    if ring > 0:
        ccx, ccy = c(0, 0); R = 380 * ring * c.S
        rp = P(GOLD, a * ring, stroke=4); rp.setPathEffect(skia.DashPathEffect.Make([18, 12], -t * 30))
        ov = skia.Rect.MakeLTRB(ccx - R * 1.2247, ccy - R * 0.7071, ccx + R * 1.2247, ccy + R * 0.7071)
        cv.drawOval(ov, P(GOLD, 0.06 * a * ring)); cv.drawOval(ov, rp)
    if badges > 0:
        for b in INNER:
            if b["icon"] is None or grow_inner.get(b["grp"], 0) <= 0: continue
            bx, by = c(b["x"] + b["w"] / 2, b["y"] + b["d"] / 2, b["z0"] + b["h"])
            badge(cv, bx, by - 64, b["icon"], a * badges * clamp(grow_inner[b["grp"]] * 2 - 0.6))

# ================================================================ scenes
def city_plan(cv, t, a, k, cx=W / 2, cy=720, sc=1.0, clusters=0.0, links=0.0):
    """architectural city plan: blocks traced, avenues, clusters as gold rings"""
    cv.save(); cv.translate(cx, cy); cv.scale(sc, sc)
    pth = skia.Path()
    for i in range(-9, 10):
        for j in range(-9, 10):
            if abs(i) + abs(j) > 13: continue
            x0, y0 = i * 64 - 26, j * 64 - 26
            pth.addRect(skia.Rect.MakeXYWH(x0, y0, 52, 52))
    cv.drawPath(pth, P((236, 232, 222), a * clamp(k * 1.4 - 0.4)))
    cv.drawPath(pth, trim_paint(INK, 0.35 * a, 1.6, clamp(k)))
    av = skia.Path(); av.moveTo(-620, -300); av.cubicTo(-200, -120, 200, 140, 620, 330)
    av.moveTo(-360, -620); av.cubicTo(-120, -200, 80, 220, 260, 620)
    cv.drawPath(av, trim_paint(WHITE, a, 22, clamp(k * 1.2)))
    cv.drawPath(av, trim_paint(INK, 0.45 * a, 2, clamp(k * 1.2)))
    CL = [(0, 0, ic_work), (-300, -260, ic_edu), (330, -210, ic_health), (-280, 290, ic_cart), (300, 300, ic_fun)]
    if links > 0:
        lp = P(GOLD, a * links, stroke=4); lp.setPathEffect(skia.DashPathEffect.Make([14, 10], -t * 30))
        for (x, y, _) in CL[1:]: cv.drawLine(0, 0, x, y, lp)
        for i in range(1, 5):
            x0, y0, _ = CL[i]; x1, y1, _ = CL[i % 4 + 1]; cv.drawLine(x0, y0, x1, y1, lp)
    for n, (x, y, ic) in enumerate(CL):
        kk = clamp(clusters * 5 - n * 0.8)
        if kk <= 0: continue
        pulse = 1 + 0.08 * math.sin(t * 4 + n)
        cv.drawCircle(x, y, 120 * ease(kk) * pulse, P(GOLD, 0.14 * a * kk)); cv.drawCircle(x, y, 120 * ease(kk) * pulse, P(GOLD, 0.8 * a * kk, stroke=4))
        cv.drawCircle(x, y, 40, P(WHITE, a * kk)); cv.drawCircle(x, y, 40, P(GOLD, a * kk, stroke=5))
        cv.save(); cv.translate(x, y); cv.scale(0.62 * ease(kk), 0.62 * ease(kk)); ic(cv, 0, 0, a * kk, INK); cv.restore()
    cv.restore()

def s_hook(cv, t, a):
    city_plan(cv, t, a, 0.22 + 0.78 * ease_io(prog(t, 0.0, 1.5)), sc=1.15 - 0.08 * t, clusters=0)
    pulse = (t * 1.6) % 1.0
    cv.drawCircle(W / 2, 720, 12, P(GOLD, a)); cv.drawCircle(W / 2, 720, 12 + 90 * pulse, P(GOLD, a * (1 - pulse), stroke=4))

def hook_overlay(cv, t):
    if t > T_EL + 0.3: return
    fo = 1 - ease(prog(t, T_EL - 0.25, 0.35))
    for i, sg in enumerate((-1, 1)):
        e = ease(prog(t, 0.0 + i * 0.06, 0.25))
        bl = 1 - 0.9 * math.exp(-((t - 1.05) / 0.06) ** 2)
        ex = W / 2 + sg * 92; ey = 96; hh = 54 * e * bl
        if hh <= 0.5: continue
        r = skia.Rect.MakeXYWH(ex - 80, ey - hh, 160, 2 * hh)
        cv.drawOval(r, P(WHITE, fo)); cv.drawOval(r, P(INK, fo, stroke=8))
        lx = 26 * math.sin(t * 4.0)
        cv.save(); cv.clipRRect(skia.RRect.MakeOval(r))
        cv.drawCircle(ex + lx, ey + 6, 36, P(NAVY, fo)); cv.drawCircle(ex + lx, ey + 6, 17, P(INK, fo)); cv.drawCircle(ex + lx + 12, ey - 8, 8, P(WHITE, fo))
        cv.restore()
    k1 = ease(prog(t, 0.0, 0.25)); k2 = ease(prog(t, wt("desarrolladores", 1, 0.8) - 0.05, 0.3))
    cv.save(); s1 = 0.8 + 0.2 * back(k1); cv.translate(W / 2, 228); cv.scale(s1, s1)
    text(cv, "¡OJO ACÁ,", 0, 0, TT_XB, 64, INK, fo * k1, "c"); cv.restore()
    cv.save(); s2 = 0.8 + 0.2 * back(k2); cv.translate(W / 2, 292); cv.scale(s2, s2)
    text(cv, "DESARROLLADORES!", 0, 0, TT_XB, 56, GOLD, fo * k2, "c"); cv.restore()

def s_zone(cv, t, u, a):
    zk = ease_io(prog(t, T_ZONA - 0.35, 1.1))
    c = Cam(lerp(1.35, 0.66, zk), 0, lerp(40, 20, zk), cy=lerp(860, 760, zk))
    trace = ease_io(prog(t, T_EL, 0.9)); fill = ease_io(prog(t, T_EL + 0.8, 0.8))
    draw_district(cv, c, t, a, show_inner_plots=zk, grow_inner={}, build_outer=0, proj_k=(trace, fill), proj_gold=0.6 * zk)
    if zk > 0.2:
        bp = P(GOLD, a * zk, stroke=4); bp.setPathEffect(skia.DashPathEffect.Make([20, 12], -t * 30))
        q = [c(-400, -400), c(400, -400), c(400, 400), c(-400, 400)]; cv.drawPath(path(q), bp)
        x_, y_ = c(400, -400); tag(cv, "ZONA", x_, y_, x_ + 40, y_ - 34, zk, fill=GOLD, fg=INK)
    tag(cv, "TU PROYECTO", *c(100, 100, 260), 300, 470, ease(prog(t, T_EL + 1.0, 0.4)) * (1 - zk))

def s_traffic(cv, t, u, a):
    city_plan(cv, t, a * 0.55, 1.0, sc=1.0)
    near = ease_io(prog(t, T_CERCA - 0.1, 1.0))
    home = (W / 2, 730)
    D = [("TRABAJO", (890, 490), (620, 640), ic_work), ("ESTUDIO", (180, 500), (450, 640), ic_edu),
         ("COMPRAS", (880, 1020), (630, 830), ic_cart), ("SALUD", (180, 1010), (440, 830), ic_health)]
    jam = 1 - near
    # congestion along the avenues
    for n in range(int(70 * jam) + 4):
        ph = (n * 0.137 + t * 0.03) % 1.0
        x = 110 + ph * 860; y = 720 + (n % 3 - 1) * 210 + (n % 2) * 8
        rrect(cv, x - 10, y - 5, 20, 10, 4, P([RED, ORANGE, GREY, NAVY][n % 4], a * 0.85 * jam))
    for i, (name, far, close, ic) in enumerate(D):
        k = ease(prog(t, T_LAS + 0.25 + i * 0.35, 0.4))
        if k <= 0: continue
        px, py = lerp(far[0], close[0], near), lerp(far[1], close[1], near)
        lc = mixc(RED, GOLD, near)
        lp = P(lc, a * k, stroke=7); lp.setPathEffect(skia.DashPathEffect.Make([16, 10], -t * (20 + 60 * near)))
        pp = skia.Path(); pp.moveTo(*home); pp.lineTo(home[0], py); pp.lineTo(px, py)
        lp2 = P(lc, a * k, stroke=7); lp2.setPathEffect(skia.DashPathEffect.Make([16, 10], -t * (20 + 60 * near)))
        cv.drawPath(pp, lp2)
        cv.drawCircle(px, py, 46, P(WHITE, a * k)); cv.drawCircle(px, py, 46, P(lc, a * k, stroke=5))
        cv.save(); cv.translate(px, py); cv.scale(0.7, 0.7); ic(cv, 0, 0, a * k, INK); cv.restore()
        text(cv, name, px, py + 78, I_XB, 20, INK, a * k * (1 - near * 0.6), "c", track=0.08)
    # home
    cv.drawCircle(*home, 52, P(NAVY, a)); text(cv, "CASA", home[0], home[1] + 9, I_XB, 22, WHITE, a, "c", track=0.08)
    if near > 0:
        R = 230 * ease(near); rp = P(GOLD, a * near, stroke=5); rp.setPathEffect(skia.DashPathEffect.Make([18, 12], -t * 30))
        cv.drawCircle(*home, R, P(GOLD, 0.07 * a * near)); cv.drawCircle(*home, R, rp)
    chip(cv, "HORAS EN TRÁFICO", 360, ease(prog(t, T_LAS + 0.6, 0.35)) * (1 - near) * a, fill=RED, fg=WHITE)
    chip(cv, "TODO CERCA", 360, near * a)

def s_cluster(cv, t, u, a):
    c = Cam(0.66 - 0.04 * ease_io(clamp(u / 7)), 0, 20, cy=770)
    gi = {"viv": prog(t, T_VIV - 0.1, 0.9), "trab": prog(t, T_TRAB - 0.1, 0.9), "com": prog(t, T_COM - 0.1, 0.9), "serv": prog(t, T_SERV - 0.1, 0.9)}
    walk = ease(prog(t, T_PIE - 0.2, 0.6))
    draw_district(cv, c, t, a, 1.0, gi, 0, walk=walk, ring=ease_io(prog(t, T_PIE - 0.1, 1.0)), proj_gold=0.6, badges=1.0)
    labels = [("VIVIENDA", T_VIV, (-1, -1, 50, 50, 190), (230, 470)), ("TRABAJO", T_TRAB, (0, -1, 65, 65, 170), (720, 430)),
              ("COMERCIO", T_COM, (0, 1, 100, 50, 36), (840, 980)), ("SERVICIOS", T_SERV, (1, 0, 157, 150, 64), (880, 760))]
    for name, tt, (i, j, dx, dy, h), (lx, ly) in labels:
        ox, oy = borg(i, j); ax, ay = c(ox + dx, oy + dy, h)
        tag(cv, name, ax, ay, lx, ly, ease(prog(t, tt + 0.15, 0.35)) * a)
    chip(cv, "CONECTADOS A PIE", 360, ease(prog(t, T_PIE, 0.4)) * a)

def s_section(cv, t, u, a):
    """architectural section-elevation of a mixed-use building and its street"""
    G = 960; X0, X1 = 170, 620
    floors = [("shop", 110), ("office", 70), ("office", 70), ("house", 58), ("house", 58), ("house", 58), ("house", 58)]
    # ground poché + hatch
    cv.drawRect(skia.Rect.MakeLTRB(70, G, 1010, 1090), P((228, 222, 210), a))
    hp = P(INK, 0.22 * a, stroke=1.4)
    for x in range(40, 1100, 18): cv.drawLine(x, G + 4, x - 110, G + 130, hp)
    cv.drawRect(skia.Rect.MakeLTRB(X0, G, X1, G + 100), P(WHITE, a)); cv.drawRect(skia.Rect.MakeLTRB(X0, G, X1, G + 100), P(INK, 0.6 * a, stroke=2))
    text(cv, "SÓTANO", (X0 + X1) / 2, G + 60, I_XB, 18, GREY, a, "c", track=0.1)
    # neighbour + street
    cv.drawRect(skia.Rect.MakeLTRB(70, 600, X0 - 6, G), P((236, 233, 226), a)); cv.drawRect(skia.Rect.MakeLTRB(70, 600, X0 - 6, G), P(INK, 0.25 * a, stroke=1.5))
    cv.drawRect(skia.Rect.MakeLTRB(X1, G - 8, 750, G), P((214, 208, 196), a))     # sidewalk
    cv.drawRect(skia.Rect.MakeLTRB(750, G - 2, 1010, G + 6), P((90, 92, 100), a))  # road
    cv.drawLine(70, G, 1010, G, P(INK, a, stroke=4))
    # floors, traced then filled, bottom to top
    y = G; tops = []
    for n, (use, fh) in enumerate(floors):
        tk = prog(t, T_Y + 0.15 + n * 0.32, 0.5); fk = prog(t, T_Y + 0.45 + n * 0.32, 0.4)
        top, left, right, win = USE[use]
        r = skia.Rect.MakeLTRB(X0, y - fh, X1, y)
        if fk > 0:
            cv.drawRect(r, P(left if use != "shop" else (250, 246, 238), a * fk))
            if use == "shop":
                for k in range(5):
                    gx = X0 + 18 + k * 86; cv.drawRect(skia.Rect.MakeXYWH(gx, y - fh + 18, 70, fh - 18), P((214, 236, 246), a * fk))
                    cv.drawLine(gx + 35, y - fh + 18, gx + 35, y, P(INK, 0.25 * a * fk, stroke=1.5))
                aw = skia.Path(); aw.moveTo(X1, y - fh + 16); aw.lineTo(X1 + 60, y - fh + 34); aw.lineTo(X1, y - fh + 34); aw.close()
                cv.drawPath(aw, P(GOLD, a * fk))
                for pn in range(4):   # people inside
                    px = X0 + 50 + ((t * 30 + pn * 110) % 400); cv.drawCircle(px, y - 34, 9, P(INK, 0.8 * a * fk)); cv.drawCircle(px, y - 52, 7, P(SKIN_S, a * fk))
            elif use == "office":
                cv.drawRect(skia.Rect.MakeLTRB(X0 + 14, y - fh + 14, X1 - 14, y - 16), P(win, a * fk))
                for k in range(8): cv.drawLine(X0 + 14 + k * 53, y - fh + 14, X0 + 14 + k * 53, y - 16, P(left, a * fk, stroke=3))
            else:
                for k in range(4):
                    wx = X0 + 22 + k * 110; cv.drawRect(skia.Rect.MakeXYWH(wx, y - fh + 12, 70, fh - 22), P(win, a * fk))
                    cv.drawRect(skia.Rect.MakeXYWH(wx - 6, y - 12, 82, 5), P(WHITE, a * fk))
            cv.drawLine(X0, y - fh, X1, y - fh, P(INK, 0.8 * a * fk, stroke=5))   # slab (cut)
        if tk > 0:
            pp = skia.Path(); pp.addRect(r); cv.drawPath(pp, trim_paint(INK, 0.8 * a, 2.5, tk))
        tops.append((y - fh, y)); y -= fh
    rk = prog(t, T_Y + 0.45 + len(floors) * 0.32, 0.5)
    if rk > 0:
        for k in range(6): cv.drawCircle(X0 + 40 + k * 76, y - 14, 16, P((96, 158, 98), a * rk))
        cv.drawLine(X0, y, X1, y, P(INK, a * rk, stroke=6))
    # sidewalk life: trees, people walking in and out
    cv.drawLine(700, G - 8, 700, G - 90, P((120, 95, 70), a, stroke=6)); cv.drawCircle(700, G - 120, 44, P((96, 158, 98), a))
    ck = ease(prog(t, T_CONEX - 0.1, 0.5))
    for pn in range(5):
        ph = (t * 0.12 + pn * 0.21) % 1.0; px = lerp(560, 760, ph) if pn % 2 else lerp(760, 560, ph)
        cv.drawCircle(px, G - 26, 10, P(GOLD if pn % 2 else INK, a * (0.35 + 0.65 * ck))); cv.drawCircle(px, G - 46, 7, P(SKIN_S, a * (0.35 + 0.65 * ck)))
    # highlights on the words
    hk = ease(prog(t, T_PLANT - 0.1, 0.4)) * a
    if hk > 0:
        g0, g1 = tops[0]; cv.drawRect(skia.Rect.MakeLTRB(X0 - 6, g0 - 6, X1 + 6, g1 + 2), P(GOLD, hk, stroke=6))
        tag(cv, "PLANTA BAJA ACTIVA", X1 - 40, g0 + 20, 820, 800, hk, fill=GOLD, fg=INK)
    uk = ease(prog(t, T_USOS - 0.1, 0.4)) * a
    if uk > 0:
        for (name, i0, i1, ly) in (("VIVIENDA", 3, 6, None), ("OFICINAS", 1, 2, None)):
            yt, yb = tops[i1][0], tops[i0][1]
            bx = 92; cv.drawLine(bx + 30, yt, bx + 30, yb, P(GOLD, uk, stroke=5))
            cv.drawLine(bx + 30, yt, bx + 50, yt, P(GOLD, uk, stroke=5)); cv.drawLine(bx + 30, yb, bx + 50, yb, P(GOLD, uk, stroke=5))
        tag(cv, "VIVIENDA", X1 + 4, (tops[6][0] + tops[3][1]) / 2, 840, 560, uk); tag(cv, "OFICINAS", X1 + 4, (tops[2][0] + tops[1][1]) / 2, 840, 720, uk)
        chip(cv, "USOS MIXTOS", 360, uk * (1 - ease(prog(t, T_CONEX - 0.1, 0.3))))
    if ck > 0:
        cv.drawRect(skia.Rect.MakeLTRB(X1, G - 14, 750, G + 2), P(GOLD, 0.9 * a * ck))
        tag(cv, "CONEXIÓN CON LA CALLE", 690, G - 10, 820, 1040, ck * a, fill=GOLD, fg=INK)
        chip(cv, "EL EDIFICIO SE ABRE A LA CALLE", 360, ck * a)

def s_value(cv, t, u, a):
    zk = ease_io(prog(t, T_SU + 0.2, 1.6))
    c = Cam(lerp(0.62, 0.40, zk), 0, 0, cy=760)
    gi = {"viv": 1, "trab": 1, "com": 1, "serv": 1}
    gv = ease_io(prog(t, T_TODA - 0.2, 1.4))
    draw_district(cv, c, t, a, 1.0, gi, build_outer=ease_io(prog(t, T_SU + 0.9, 2.6)), gold_value=gv, outer_plots=zk,
                  walk=0.8, proj_gold=1.0)
    # value ripples
    for n in range(3):
        ph = ((t - T_TODA) * 0.6 + n / 3) % 1.0
        if t < T_TODA: break
        ccx, ccy = c(0, 0); R = 700 * ph * c.S
        cv.drawOval(skia.Rect.MakeLTRB(ccx - R * 1.2247, ccy - R * 0.7071, ccx + R * 1.2247, ccy + R * 0.7071), P(GOLD, a * (1 - ph) * 0.9, stroke=4))
    chip(cv, "TODA LA ZONA GANA VALOR", 360, ease(prog(t, T_TODA, 0.4)) * a)

def s_city(cv, t, u, a):
    zk = ease_io(prog(t, T_COMO, 2.0))
    city_plan(cv, t, a, 1.0, sc=lerp(1.25, 0.78, zk), clusters=ease(prog(t, T_COMO + 0.3, 2.2)), links=ease(prog(t, T_ENT - 0.2, 0.8)))
    chip(cv, "ENTIENDE LA ZONA", 360, ease(prog(t, T_ENT, 0.4)) * a)

def s_outro(cv, t, u, a):
    k = prog(t, T_BUILD + 0.1, 0.7)
    if k > 0:
        sc = 0.7 + 0.3 * back(k)
        cv.save(); cv.translate(W / 2, 560); cv.scale(sc, sc); draw_logo(cv, 0, 0, 720, ease(k)); cv.restore()
    c2 = ease(prog(t, T_BUILD + 0.9, 0.5))
    if c2 > 0:
        rrect(cv, W / 2 - 250, 900 + (1 - c2) * 16, 500, 76, 38, P(GOLD, c2))
        text(cv, "www.bcarqstudio.com", W / 2, 950 + (1 - c2) * 16, I_XB, 34, INK, c2, "c", track=0.04)

FN = {"hook": lambda cv, t, u, a: s_hook(cv, t, a), "zone": s_zone, "traffic": s_traffic, "cluster": s_cluster,
      "section": s_section, "value": s_value, "city": s_city}
def frame(t):
    s = skia.Surface(W, H); cv = s.getCanvas()
    background(cv, t)
    card(cv, 1 - ease(prog(t, T_BUILD - 0.1, 0.35)))
    for i, (s0, e0, key) in enumerate(SCENES):
        if not (s0 - 0.35 <= t < e0 + 0.35): continue
        fin = ease(prog(t, s0 - 0.15, 0.3)) if i > 0 else 1.0
        fout = (1 - ease(prog(t, e0 - 0.15, 0.3))) if i < len(SCENES) - 1 else 1.0
        a = fin * fout
        if a <= 0: continue
        if key == "outro": s_outro(cv, t, t - s0, a); continue
        cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(CARD, 46, 46))
        FN[key](cv, t, t - s0, a)
        cv.restore()
        if key in TITLES:
            ta = ease(prog(t, s0 + 0.05, 0.35)) * fout
            text(cv, TITLES[key], W / 2, 280 + (1 - ta) * 20, TT_XB, 54, GOLD, ta, "c", track=0.03)
    hook_overlay(cv, t)
    blinks = [b for b in (3.1, 7.4, 12.2, 16.9, 21.5, 26.2, 30.8) if abs(b - WINK) > 0.6]
    character(cv, t, MOUTH(t), blinks=blinks, winks=(WINK,), tilt_window=(T_BUILD, T_BUILD + 2.4))
    SUBS.draw(cv, t)
    return s

def main():
    if "--times" in args: print(dict(EL=T_EL, ZONA=T_ZONA, LAS=T_LAS, ESO=T_ESO, Y=T_Y, SU=T_SU, COMO=T_COMO, BUILD=T_BUILD, DUR=DUR)); return
    if "--preview" in args:
        for t in [float(x) for x in args[args.index("--preview") + 1].split(",")]:
            frame(t).makeImageSnapshot().save(f"/home/user/work/r11/prev/f_{t:05.2f}.png", skia.kPNG)
        return
    out = [a for a in args if a.endswith(".mp4")][0]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)):
        enc.stdin.write(frame(n / FPS).makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType).tobytes())
    enc.stdin.close(); enc.wait()
    print(json.dumps({"wink": WINK, "dur": DUR}))

if __name__ == "__main__":
    main()
