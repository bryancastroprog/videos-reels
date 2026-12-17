"""Reel 12 - La esencia de la zona (Build and Create Studio)
usage: reel12.py OUT.mp4 [--audio voice.wav --words words.json] | --preview t1,t2,..."""
import sys, math, json, subprocess, random
sys.path.insert(0, "/home/user/work"); sys.path.insert(0, "/home/user/work/r11")
from base10 import *
import reel11 as K
from icons import ic_cart, ic_health, ic_edu, ic_shop, ic_fun, ic_work
Cam, box, shadow, plot, tree, badge, tag, chip, trim_paint = K.Cam, K.box, K.shadow, K.plot, K.tree, K.badge, K.tag, K.chip, K.trim_paint
borg, BS, INNER, PROJECT, PARK, depth = K.borg, K.BS, K.INNER, K.PROJECT, K.PARK, K.depth

DUR = 39.2
SCRIPT = [
    (0.0, 1.9, "¡Ojo acá, desarrolladores!"),
    (2.2, 6.4, "Cada zona tiene una identidad. Y esa identidad la definen sus vecinos."),
    (6.7, 9.6, "Hay zonas verdes, donde la gente busca naturaleza y aire libre."),
    (9.9, 12.8, "Zonas deportivas, donde la vida gira alrededor del movimiento."),
    (13.1, 16.1, "Zonas que viven de día… y zonas que despiertan de noche."),
    (16.4, 20.8, "Antes de diseñar, pregúntate: ¿quién vive aquí hoy? ¿Y quién va a vivir aquí mañana?"),
    (21.1, 23.2, "Esa respuesta te lleva a un segmento específico."),
    (23.5, 29.0, "Cuando tu proyecto gira en torno a la esencia de la zona, es más fácil acertarle… y reducir el riesgo de tu inversión."),
    (29.3, 33.4, "Como arquitecto, te recomiendo: lee la esencia de la zona antes de invertir."),
    (33.8, 37.2, "Te apoyamos a diseñarlo en Build and Create Studio."),
]
KEY = {"identidad", "vecinos", "gira", "torno", "acertarle", "reducir", "esencia", "verdes", "naturaleza", "deportivas", "movimiento", "día", "noche", "hoy", "mañana", "segmento",
       "específico", "riesgo", "inversión", "arquitecto", "lee", "zona"}
args = sys.argv[1:]
WORDS = script_words(SCRIPT)
if "--words" in args:
    WORDS = json.load(open(args[args.index("--words") + 1])); DUR = round(WORDS[-1]["e"] + 2.0, 2)
def norm(s): return s.strip("¡!¿?.,:…").lower()
def wt(word, nth=1, default=None):
    k = 0
    for w in WORDS:
        if norm(w["t"]).startswith(word):
            k += 1
            if k == nth: return w["s"]
    return default
MOUTH = Mouth([(s, e) for s, e, _ in SCRIPT])
if "--audio" in args: MOUTH.load(args[args.index("--audio") + 1])

T_CADA = wt("cada", 1, 2.2); T_ESEN = wt("identidad", 1, 3.6); T_VEC = wt("vecinos", 1, 5.8)
T_VERDES = wt("hay", 1, 6.5); T_DEP = wt("zonas", 2, 9.7); T_DN = wt("zonas", 3, 12.9); T_NOCHE = wt("despiertan", 1, 14.6)
T_ANTES = wt("antes", 1, 16.2); T_HOY = wt("hoy", 1, 18.3); T_MAN = wt("mañana", 1, 20.0)
T_ESA = wt("esa", 1, 20.9); T_SEG = wt("segmento", 1, 22.0); T_Y2 = wt("cuando", 1, 23.5) - 0.1; T_GIRA = wt("gira", 2, 24.4); T_ACER = wt("acertarle", 1, 27.0); T_REDU = wt("reducir", 1, 27.8)
T_COMO = wt("como", 1, 27.3); T_LEE = wt("lee", 1, 29.3); T_BUILD = wt("build", 1, 35.4); _ap = wt("apoyamos"); T_TE = _ap - 0.15 if _ap else T_BUILD - 0.05
END_VOICE = WORDS[-1]["e"]; WINK = min(DUR - 1.4, END_VOICE + 0.6)
SUBS = Subs(WORDS, KEY, window=(T_CADA - 0.05, T_TE - 0.1))
SCENES = [(0.0, T_CADA, "hook"), (T_CADA - 0.15, T_VERDES, "essence"), (T_VERDES, T_DEP, "green"), (T_DEP, T_DN, "sport"),
          (T_DN, T_ANTES, "night"), (T_ANTES, T_Y2, "people"), (T_Y2, T_COMO, "risk"), (T_COMO, T_TE, "layers"), (T_TE, DUR, "outro")]
TITLES = {"risk": "LA ESENCIA AL CENTRO", "essence": "LA IDENTIDAD DE LA ZONA", "green": "ZONA ECOLÓGICA", "sport": "ZONA DEPORTIVA", "night": "DÍA Y NOCHE",
          "people": "¿QUIÉN LA HABITA?", "risk": "LA ESENCIA AL CENTRO", "layers": "LEE LA ZONA"}

GREEN = (96, 158, 98); GREEN_T = (150, 200, 140); COURT = (92, 150, 170); NIGHT = (22, 30, 52)
def CAM(): return Cam(0.60, 0, 20, cy=770)

# ---------------------------------------------------------------- district variants
def buildings(mode, g=1.0):
    out = [dict(b) for b in PROJECT] + [dict(b) for b in INNER]
    for b in out:
        if mode == "green" and b["use"] in ("house", "office"): b["top"] = mixc(b.get("top", K.USE[b["use"]][0]), GREEN_T, g)
    return out

def draw_zone(cv, c, t, a, mode="base", k=1.0, trace=1.0, fill=1.0):
    for i in range(-1, 2):
        for j in range(-1, 2):
            ox, oy = borg(i, j)
            f = (240, 236, 226)
            if mode == "green": f = mixc(f, (196, 224, 180), k)
            if (i, j) == PARK: f = (170, 212, 156)
            plot(cv, c, ox, oy, BS, BS, a, trace, fill=f, hatch=(i, j) not in ((0, 0), PARK))
    bs = buildings(mode, k)
    for b in bs: shadow(cv, c, b, a * fill)
    extra = []
    if mode == "green":   # trees everywhere + green streets
        rr = random.Random(3)
        for n in range(46):
            i, j = rr.choice([-1, 0, 1]), rr.choice([-1, 0, 1]); ox, oy = borg(i, j)
            x, y = ox + rr.choice([5, 195, rr.uniform(0, 200)]), oy + rr.choice([5, 195, rr.uniform(0, 200)])
            extra.append(("tree", x, y, clamp(k * 3 - n * 0.05)))
    if mode == "sport":
        for (i, j) in ((-1, 1), (1, -1)):
            ox, oy = borg(i, j)
            q = [c(ox + 15, oy + 15), c(ox + 185, oy + 15), c(ox + 185, oy + 105), c(ox + 15, oy + 105)]
            cv.drawPath(K.path(q), P(COURT, a * k)); cv.drawPath(K.path(q), P(WHITE, a * k, stroke=2.5))
            cv.drawLine(*c(ox + 100, oy + 15), *c(ox + 100, oy + 105), P(WHITE, a * k, stroke=2.5))
    for b in sorted(bs, key=depth):
        if mode == "sport" and b in bs and b.get("blk") == (1, -1) and b["use"] == "shop": continue
        box(cv, c, b, a, trace, fill)
    for kind, x, y, kk in extra:
        if kk > 0: tree(cv, c, x, y, 13, a * kk)
    if mode == "sport":   # running loop + runners
        lp = P(ORANGE, a * k, stroke=5); lp.setPathEffect(skia.DashPathEffect.Make([14, 8], -t * 60))
        loop = [c(-390, -390), c(390, -390), c(390, 390), c(-390, 390)]
        cv.drawPath(K.path(loop), lp)
        for n in range(10):
            ph = (t * 0.16 + n * 0.1) % 1.0; side = int(ph * 4); f = ph * 4 - side
            P0 = [(-390, -390), (390, -390), (390, 390), (-390, 390)]
            x0, y0 = P0[side]; x1, y1 = P0[(side + 1) % 4]
            px, py = c(lerp(x0, x1, f), lerp(y0, y1, f))
            cv.drawCircle(px, py - 9, 7, P(ORANGE if n % 2 else INK, a * k)); cv.drawCircle(px, py - 20, 5, P(SKIN_S, a * k))

def night_overlay(cv, c, t, a, n):
    if n <= 0: return
    cv.drawRect(CARD, P(NIGHT, 0.78 * n * a))
    glow = P(GOLD, a * n); glow.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7))
    rr = random.Random(5)
    for b in buildings("base"):
        h = b["h"]; z0 = b.get("z0", 0)
        for r in range(int(h / 34)):
            for k in range(2):
                if rr.random() < 0.45: continue
                px, py = c(b["x"] + 15 + k * 30, b["y"] + b["d"], z0 + 16 + r * 34)
                cv.drawRect(skia.Rect.MakeXYWH(px, py - 8, 10, 8), P((255, 214, 140), a * n * (0.75 + 0.25 * math.sin(t * 3 + r + k))))
        if b["use"] == "shop":   # restaurants / night life glow
            px, py = c(b["x"] + b["w"] / 2, b["y"] + b["d"], z0 + 10)
            cv.drawCircle(px, py, 34, P(GOLD, 0.35 * a * n)); cv.drawCircle(px, py, 12, glow)
    for v in (-130, 130):   # street lamps
        for s_ in range(-390, 391, 78):
            for (x, y) in ((s_, v), (v, s_)):
                px, py = c(x, y); cv.drawCircle(px, py, 5, glow)

# ---------------------------------------------------------------- scenes
def s_hook(cv, t, a):
    c = Cam(0.60 + 0.05 * t, 0, 20, cy=770)
    draw_zone(cv, c, t, a, trace=0.25 + 0.75 * ease_io(prog(t, 0, 1.4)), fill=0)
    sw = (t * 0.9) % 1.0; x = 70 + sw * 940
    cv.drawRect(skia.Rect.MakeLTRB(x - 60, 330, x, 1090), P(GOLD, 0.10 * a)); cv.drawLine(x, 330, x, 1090, P(GOLD, a, stroke=4))

def hook_overlay(cv, t):
    if t > T_CADA + 0.3: return
    fo = 1 - ease(prog(t, T_CADA - 0.25, 0.35))
    for i, sg in enumerate((-1, 1)):
        e = ease(prog(t, i * 0.06, 0.25)); bl = 1 - 0.9 * math.exp(-((t - 1.05) / 0.06) ** 2)
        ex = W / 2 + sg * 92; ey = 96; hh = 54 * e * bl
        if hh <= 0.5: continue
        r = skia.Rect.MakeXYWH(ex - 80, ey - hh, 160, 2 * hh)
        cv.drawOval(r, P(WHITE, fo)); cv.drawOval(r, P(INK, fo, stroke=8))
        lx = 26 * math.sin(t * 4.0)
        cv.save(); cv.clipRRect(skia.RRect.MakeOval(r))
        cv.drawCircle(ex + lx, ey + 6, 34, P(NAVY, fo)); cv.drawCircle(ex + lx, ey + 6, 16, P(INK, fo)); cv.drawCircle(ex + lx + 12, ey - 8, 8, P(WHITE, fo))
        cv.restore()
    k1 = ease(prog(t, 0.0, 0.25)); k2 = ease(prog(t, wt("desarrolladores", 1, 0.8) - 0.05, 0.3))
    cv.save(); s1 = 0.8 + 0.2 * back(k1); cv.translate(W / 2, 228); cv.scale(s1, s1); text(cv, "¡OJO ACÁ,", 0, 0, TT_XB, 64, INK, fo * k1, "c"); cv.restore()
    cv.save(); s2 = 0.8 + 0.2 * back(k2); cv.translate(W / 2, 292); cv.scale(s2, s2); text(cv, "DESARROLLADORES!", 0, 0, TT_XB, 56, GOLD, fo * k2, "c"); cv.restore()

NEIGH = [(-130, -330), (-130, -170), (-130, 40), (-130, 260), (130, -300), (130, -60), (130, 200), (130, 340),
         (-300, -130), (-60, -130), (240, -130), (-250, 130), (40, 130), (300, 130), (-330, 330), (330, -330)]
def s_essence(cv, t, u, a):
    c = CAM()
    draw_zone(cv, c, t, a, trace=1.0, fill=ease_io(prog(t, T_CADA, 1.0)))
    # magnifier reading the zone's identity
    k = ease(prog(t, T_ESEN - 0.1, 0.5)) * (1 - ease(prog(t, T_VEC - 0.2, 0.4)))
    if k > 0:
        ang = (t - T_ESEN) * 1.4; mx, my = W / 2 + 190 * math.cos(ang), 760 + 110 * math.sin(ang)
        cv.drawCircle(mx, my, 92 * k, P(GOLD, 0.12 * a * k)); cv.drawCircle(mx, my, 92 * k, P(GOLD, a * k, stroke=7))
        cv.drawLine(mx + 66 * k, my + 66 * k, mx + 120 * k, my + 120 * k, P(GOLD, a * k, stroke=14))
    # the neighbours appear on every street: they define the identity
    for n, (x, y) in enumerate(NEIGH):
        kk = ease(prog(t, T_VEC - 0.15 + n * 0.06, 0.35))
        if kk <= 0: continue
        px, py = c(x, y)
        pulse = (t * 1.2 + n * 0.13) % 1.0
        cv.drawOval(skia.Rect.MakeXYWH(px - 30 * pulse - 10, py - 12 * pulse - 4, 60 * pulse + 20, 24 * pulse + 8), P(GOLD, a * kk * (1 - pulse), stroke=3))
        figure(cv, px, py, 0.95 * back(kk) if kk < 1 else 0.95, GOLD if n % 3 == 0 else NAVY, a * kk, kind=n % 4)
    chip(cv, "IDENTIDAD DE ZONA", 360, ease(prog(t, T_ESEN + 0.2, 0.4)) * (1 - ease(prog(t, T_VEC - 0.1, 0.3))) * a)
    chip(cv, "LA DEFINEN SUS VECINOS", 360, ease(prog(t, T_VEC, 0.4)) * a)

def mode_scene(mode, t0, label, ic):
    def f(cv, t, u, a):
        c = CAM(); k = ease_io(prog(t, t0 - 0.1, 1.0))
        draw_zone(cv, c, t, a, mode=mode, k=k)
        badge(cv, W / 2, 470, ic, ease(prog(t, t0 + 0.4, 0.4)) * a, sc=0.75)
        chip(cv, label, 360, ease(prog(t, t0 + 0.6, 0.4)) * a)
    return f
def ic_leaf(cv, x, y, a, c_):
    p = skia.Path(); p.moveTo(x - 30, y + 30); p.cubicTo(x - 34, y - 30, x + 20, y - 40, x + 36, y - 36); p.cubicTo(x + 34, y + 20, x - 10, y + 36, x - 30, y + 30); cv.drawPath(p, P(GREEN, a))
    cv.drawLine(x - 30, y + 30, x + 14, y - 14, P(WHITE, a, stroke=4))
def ic_run(cv, x, y, a, c_):
    cv.drawCircle(x + 8, y - 28, 9, P(c_, a)); pp = P(c_, a, stroke=8)
    cv.drawLine(x + 4, y - 16, x - 6, y + 8, pp); cv.drawLine(x - 6, y + 8, x + 14, y + 30, pp); cv.drawLine(x - 6, y + 8, x - 26, y + 26, pp)
    cv.drawLine(x + 2, y - 10, x + 22, y - 2, pp); cv.drawLine(x + 2, y - 10, x - 20, y - 6, pp)
s_green = mode_scene("green", T_VERDES, "NATURALEZA Y AIRE LIBRE", ic_leaf)
s_sport = mode_scene("sport", T_DEP, "VIDA EN MOVIMIENTO", ic_run)

def s_night(cv, t, u, a):
    c = CAM(); n = ease_io(prog(t, T_NOCHE - 0.35, 0.7))
    draw_zone(cv, c, t, a)
    night_overlay(cv, c, t, a, n)
    # sun -> moon
    sx, sy = 880, 470
    cv.drawCircle(sx, sy, 34, P(GOLD, a * (1 - n)))
    if n > 0:
        cv.drawCircle(sx, sy, 34, P((236, 236, 246), a * n)); cv.drawCircle(sx + 16, sy - 10, 30, P(NIGHT, a * n * 0.95))
    chip(cv, "ACTIVIDAD DIURNA", 360, ease(prog(t, T_DN + 0.3, 0.4)) * clamp(1 - 2 * n) * a)
    chip(cv, "ACTIVIDAD NOCTURNA", 360, clamp(2 * n - 1) * a, fill=GOLD)

def figure(cv, x, y, s, c_, a, kind=0):
    cv.drawCircle(x, y - 62 * s, 13 * s, P(c_, a))
    pth = skia.Path(); pth.addRoundRect(skia.Rect.MakeXYWH(x - 15 * s, y - 46 * s, 30 * s, 40 * s), 12 * s, 12 * s); cv.drawPath(pth, P(c_, a))
    cv.drawLine(x - 7 * s, y - 8 * s, x - 9 * s, y + 18 * s, P(c_, a, stroke=7 * s)); cv.drawLine(x + 7 * s, y - 8 * s, x + 9 * s, y + 18 * s, P(c_, a, stroke=7 * s))
    if kind == 1: cv.drawCircle(x + 26 * s, y + 10 * s, 9 * s, P(c_, a, stroke=3 * s))           # bike wheel / ball
    if kind == 2: rrect(cv, x + 14 * s, y - 34 * s, 16 * s, 22 * s, 3 * s, P(c_, a))            # briefcase
    if kind == 3: cv.drawLine(x + 16 * s, y - 40 * s, x + 30 * s, y - 60 * s, P(c_, a, stroke=3 * s))  # dog leash-ish

def s_people(cv, t, u, a):
    G1, G2 = 640, 950
    cv.drawLine(130, G1, 950, G1, P(INK, 0.25 * a, stroke=2)); cv.drawLine(130, G2, 950, G2, P(INK, 0.25 * a, stroke=2))
    kh = ease(prog(t, T_HOY - 0.4, 0.5)); km = ease(prog(t, T_MAN - 0.4, 0.5))
    text(cv, "HOY", 130, G1 - 165, I_XB, 26, GREY, a * kh, track=0.1); text(cv, "MAÑANA", 130, G2 - 165, I_XB, 26, GOLD, a * km, track=0.1)
    seg = ease(prog(t, T_SEG - 0.1, 0.6))
    rr = random.Random(9)
    for row, (gy, kk, colr) in enumerate(((G1, kh, (150, 156, 168)), (G2, km, NAVY))):
        for n in range(9):
            x = 175 + n * 92; s = 1.45 + rr.uniform(-0.15, 0.1)
            k = clamp(kk * 3 - n * 0.2)
            target = row == 1 and n in (3, 4, 5)
            cc = GOLD if (target and seg > 0) else colr
            al = a * k * (1 - 0.65 * seg * (0 if target else 1))
            figure(cv, x, gy, s, cc, al, kind=rr.choice([0, 1, 2, 3]))
    if seg > 0:
        cx, cy = 175 + 4 * 92, G2 - 40
        cv.drawOval(skia.Rect.MakeXYWH(cx - 175, cy - 140, 350, 230), P(GOLD, a * seg, stroke=5))
        chip(cv, "TU SEGMENTO", 360, seg * a)

def ic_moon(cv, x, y, a, c_):
    cv.drawCircle(x, y, 30, P(c_, a)); cv.drawCircle(x + 14, y - 10, 26, P(WHITE, a))
def ic_people(cv, x, y, a, c_):
    for dx in (-18, 18):
        cv.drawCircle(x + dx, y - 16, 10, P(c_, a)); rrect(cv, x + dx - 13, y - 4, 26, 30, 10, P(c_, a))
def s_risk(cv, t, u, a):
    """the project at the centre, the zone's essence orbiting it, a target hit, risk going down"""
    c = Cam(0.92, 0, 0, cy=880)
    tk = ease_io(prog(t, T_Y2, 0.7)); fk = ease_io(prog(t, T_Y2 + 0.5, 0.7))
    # ground target around the project (appears on "acertarle")
    hk = ease(prog(t, T_ACER - 0.2, 0.5))
    if hk > 0:
        ccx, ccy = c(0, 0)
        for r, colr in ((330, INK), (250, GOLD), (170, INK)):
            R = r * c.S * ease(hk)
            ov = skia.Rect.MakeLTRB(ccx - R * 1.2247, ccy - R * 0.7071, ccx + R * 1.2247, ccy + R * 0.7071)
            cv.drawOval(ov, P(colr, 0.05 * a * hk)); cv.drawOval(ov, P(colr, 0.8 * a * hk, stroke=4))
    bs = [dict(b) for b in PROJECT]
    for b in bs: shadow(cv, c, b, a * fk)
    plot(cv, c, -100, -100, 200, 200, a, tk)
    for b in sorted(bs, key=depth): box(cv, c, b, a, tk, fk, gold_edge=0.5 * fk + 0.5 * hk)
    # essence orbiting the project ("gira en torno")
    ok = ease(prog(t, T_GIRA - 0.2, 0.6))
    if ok > 0:
        ccx, ccy = c(0, 0, 120); R = 300 * c.S
        op = P(GOLD, 0.6 * a * ok, stroke=3); op.setPathEffect(skia.DashPathEffect.Make([14, 10], -t * 30))
        cv.drawOval(skia.Rect.MakeLTRB(ccx - R * 1.2247, ccy - R * 0.7071, ccx + R * 1.2247, ccy + R * 0.7071), op)
        for n, ic in enumerate((ic_leaf, ic_run, ic_moon, ic_people)):
            ang = (t - T_GIRA) * 0.9 + n * math.pi / 2
            bx, by = ccx + R * 1.2247 * math.cos(ang), ccy + R * 0.7071 * math.sin(ang)
            kk = clamp(ok * 3 - n * 0.4)
            cv.drawCircle(bx, by, 40 * kk, P(WHITE, a * kk)); cv.drawCircle(bx, by, 40 * kk, P(GOLD, a * kk, stroke=5))
            cv.save(); cv.translate(bx, by); cv.scale(0.62 * kk, 0.62 * kk); ic(cv, 0, 0, a * kk, INK); cv.restore()
    # arrow hitting the bullseye on "acertarle"
    ak = ease_io(prog(t, T_ACER - 0.1, 0.45))
    if ak > 0:
        tx, ty = c(0, 0, 230)
        sx, sy = 150, 420
        ex, ey = lerp(sx, tx, ak), lerp(sy, ty, ak); dx, dy = tx - sx, ty - sy; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
        cv.drawLine(ex - ux * 150, ey - uy * 150, ex, ey, P(INK, a, stroke=7))
        cv.drawPath(K.path([(ex + ux * 22, ey + uy * 22), (ex - uy * 14, ey + ux * 14), (ex + uy * 14, ey - ux * 14)]), P(INK, a))
        cv.drawPath(K.path([(ex - ux * 150, ey - uy * 150), (ex - ux * 120 - uy * 16, ey - uy * 120 + ux * 16), (ex - ux * 112, ey - uy * 112)]), P(GOLD, a))
        if ak >= 1:
            fl = prog(t, T_ACER + 0.35, 0.5)
            cv.drawCircle(tx, ty, 20 + 90 * fl, P(GOLD, a * (1 - fl), stroke=6))
    # risk bar (illustrative)
    rk = ease_io(prog(t, T_REDU - 0.1, 1.0)); bk = ease(prog(t, T_REDU - 0.3, 0.3)) * a
    if bk > 0:
        text(cv, "RIESGO", 140, 400, I_XB, 24, INK, bk, track=0.1)
        rrect(cv, 140, 416, 800, 30, 15, P(LIGHT_C, bk)); rrect(cv, 140, 416, 800 * lerp(0.85, 0.25, rk), 30, 15, P(mixc(RED, GREEN, rk), bk))
        text(cv, "Ilustrativo", 940, 478, I_M, 20, GREY, bk * rk, "r")
    chip(cv, "ES MÁS FÁCIL ACERTARLE", 360, ease(prog(t, T_ACER + 0.3, 0.4)) * (1 - ease(prog(t, T_REDU - 0.4, 0.3))) * a)

def s_layers(cv, t, u, a):
    """exploded site-analysis axonometric: base + layers that lift"""
    c = Cam(0.44, 0, 0, cx=470, cy=880)
    L = [("QUIÉN LA HABITA", NAVY, "people"), ("DÍA Y NOCHE", NIGHT, "night"), ("DEPORTIVA", COURT, "sport"), ("ECOLÓGICA", GREEN, "green")]
    lift = ease_io(prog(t, T_COMO + 0.2, 1.6))
    # base district
    draw_zone(cv, c, t, a)
    for n, (name, colr, kind) in enumerate(L):
        k = clamp(lift * 4 - n * 0.6)
        if k <= 0: continue
        z = (150 + n * 120) * ease_io(k)
        q = [c(-400, -400, z), c(400, -400, z), c(400, 400, z), c(-400, 400, z)]
        cv.drawPath(K.path(q), P(WHITE, 0.55 * a * k)); cv.drawPath(K.path(q), P(colr, 0.9 * a * k, stroke=3))
        rr = random.Random(20 + n)
        for m in range(14):
            x, y = rr.uniform(-360, 360), rr.uniform(-360, 360); px, py = c(x, y, z)
            if kind == "green": cv.drawOval(skia.Rect.MakeXYWH(px - 22, py - 10, 44, 20), P(GREEN, 0.75 * a * k))
            elif kind == "sport": rrect(cv, px - 18, py - 7, 36, 14, 3, P(COURT, 0.8 * a * k))
            elif kind == "night": cv.drawCircle(px, py, 6, P(GOLD, a * k))
            else: cv.drawCircle(px, py - 6, 6, P(colr, a * k)); cv.drawCircle(px, py - 15, 4, P(SKIN_S, a * k))
        ax, ay = c(400, -400, z)
        tag(cv, name, ax, ay, 880, ay - 10, ease(prog(t, T_COMO + 0.6 + n * 0.3, 0.4)) * a, fill=colr if kind != "people" else INK)
    chip(cv, "ANTES DE INVERTIR", 360, ease(prog(t, T_LEE, 0.4)) * a)

def s_outro(cv, t, u, a):
    for i, (ln, col) in enumerate((("TE APOYAMOS", INK), ("A DISEÑARLO", GOLD))):
        h = ease(prog(t, T_TE + 0.05 + i * 0.35, 0.45))
        if h > 0: text(cv, ln, W / 2, 290 + i * 92 + (1 - h) * 30, TT_XB, 84, col, h, "c", track=0.02)
    k = prog(t, T_BUILD + 0.1, 0.7)
    if k > 0:
        sc = 0.7 + 0.3 * back(k); cv.save(); cv.translate(W / 2, 720); cv.scale(sc, sc); draw_logo(cv, 0, 0, 720, ease(k)); cv.restore()
    c2 = ease(prog(t, T_BUILD + 0.9, 0.5))
    if c2 > 0:
        rrect(cv, W / 2 - 250, 1060 + (1 - c2) * 16, 500, 76, 38, P(GOLD, c2))
        text(cv, "www.bcarqstudio.com", W / 2, 1110 + (1 - c2) * 16, I_XB, 34, INK, c2, "c", track=0.04)

FN = {"hook": lambda cv, t, u, a: s_hook(cv, t, a), "essence": s_essence, "green": s_green, "sport": s_sport, "night": s_night,
      "people": s_people, "risk": s_risk, "layers": s_layers}
def frame(t):
    s = skia.Surface(W, H); cv = s.getCanvas()
    background(cv, t)
    card(cv, 1 - ease(prog(t, T_TE - 0.1, 0.35)))
    for i, (s0, e0, key) in enumerate(SCENES):
        if not (s0 - 0.35 <= t < e0 + 0.35): continue
        fin = ease(prog(t, s0 - 0.15, 0.3)) if i > 0 else 1.0
        fout = (1 - ease(prog(t, e0 - 0.15, 0.3))) if i < len(SCENES) - 1 else 1.0
        a = fin * fout
        if a <= 0: continue
        if key == "outro": s_outro(cv, t, t - s0, a); continue
        cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(CARD, 46, 46)); FN[key](cv, t, t - s0, a); cv.restore()
        if key in TITLES:
            ta = ease(prog(t, s0 + 0.05, 0.35)) * fout
            text(cv, TITLES[key], W / 2, 280 + (1 - ta) * 20, TT_XB, 54, GOLD, ta, "c", track=0.03)
    hook_overlay(cv, t)
    blinks = [b for b in (3.1, 7.4, 12.2, 17.3, 21.5, 26.2, 30.1) if abs(b - WINK) > 0.6]
    character(cv, t, MOUTH(t), blinks=blinks, winks=(WINK,), tilt_window=(T_TE, T_BUILD + 2.4))
    SUBS.draw(cv, t)
    return s

def main():
    if "--times" in args: print({k: round(v, 2) for k, v in dict(CADA=T_CADA, VERDES=T_VERDES, DEP=T_DEP, DN=T_DN, ANTES=T_ANTES, Y2=T_Y2, GIRA=T_GIRA, ACER=T_ACER, REDU=T_REDU, COMO=T_COMO, TE=T_TE, BUILD=T_BUILD, DUR=DUR).items()}); return
    if "--preview" in args:
        for t in [float(x) for x in args[args.index("--preview") + 1].split(",")]:
            frame(t).makeImageSnapshot().save(f"/home/user/work/r12/prev/f_{t:05.2f}.png", skia.kPNG)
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
