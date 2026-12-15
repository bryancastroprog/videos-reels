"""Reel 10 - ¿Qué pasará con el tráfico en los próximos años?  (Build and Create Studio)
usage: reel10.py OUT.mp4 [--audio voice.wav --words words.json] | --preview t1,t2,..."""
import sys, math, json, subprocess
sys.path.insert(0, "/home/user/work")
from base10 import *

DUR = 42.6
SCRIPT = [
    (0.4, 6.0, "Si antes trasladarte de una zona a otra te tomaba una hora, hoy puede tomarte dos."),
    (6.3, 9.0, "¿Qué pasará cuando sean tres o incluso cuatro?"),
    (9.4, 13.0, "Como desarrolladores inmobiliarios, debemos anticiparnos a esta realidad."),
    (13.4, 23.0, "Cada zona de la ciudad representa una oportunidad para satisfacer las necesidades cotidianas de sus habitantes: "
                 "supermercados, salud, educación, comercio, entretenimiento y espacios de trabajo."),
    (23.4, 29.6, "Como desarrollador, te recomiendo prestar especial atención a estas necesidades y a cómo evolucionarán en los próximos años."),
    (30.0, 36.4, "Porque el futuro del desarrollo inmobiliario no consiste únicamente en construir más, sino en acercar la ciudad a las personas."),
    (36.8, 40.0, "Build and Create Studio. Diseñamos pensando en el futuro."),
]
KEY = {"arquitecto", "anticiparte", "hora", "dos", "tres", "cuatro", "anticiparnos", "zona", "oportunidad", "necesidades", "supermercados", "salud", "educación",
       "comercio", "entretenimiento", "trabajo", "evolucionarán", "futuro", "construir", "más", "acercar", "ciudad", "personas"}

args = sys.argv[1:]
WORDS = script_words(SCRIPT)
if "--words" in args:
    WORDS = json.load(open(args[args.index("--words") + 1]))
    for w in WORDS:
        if w["t"] == "si": w["t"] = "Si"
    DUR = round(WORDS[-1]["e"] + 2.0, 2)
def wt(word, nth=1, default=None):
    """start time of the nth occurrence of a word (accent-insensitive prefix match)"""
    k = 0
    for w in WORDS:
        if w["t"].strip("¡!¿?.,:").lower().startswith(word):
            k += 1
            if k == nth: return w["s"]
    return default
MOUTH = Mouth([(s, e) for s, e, _ in SCRIPT])
if "--audio" in args: MOUTH.load(args[args.index("--audio") + 1])
T_SI = wt("si", 1, 0.4)
SUBS = Subs(WORDS, KEY, window=(T_SI - 0.05, wt("build", 1, 36.8) - 0.1))

# scene boundaries from the narration
T_HOUR1 = wt("hora", 1, 3.6); T_DOS = wt("dos", 1, 5.6); T_TRES = wt("tres", 1, 7.4); T_CUATRO = wt("cuatro", 1, 8.4)
T_COMO = wt("eres", 1, None) and wt("si", 2) or wt("como", 1, 9.4); T_CADA = wt("cada", 1, 13.4); T_COMO2 = wt("arquitecto", 1, None) and wt("como", 2) or wt("como", 3, None) or wt("como", 2, 23.4); T_PORQUE = wt("porque", 1, 30.0)
T_SINO = wt("sino", 1, 33.6); T_BUILD = wt("build", 1, 36.8)
END_VOICE = WORDS[-1]["e"]
WINK = min(DUR - 1.4, END_VOICE + 0.6)
SCENES = ([(0.0, T_SI, "hook")] if T_SI > 1.0 else []) + [(max(0.0, T_SI - 0.25), T_COMO - 0.2, "traffic"), (T_COMO - 0.2, T_CADA - 0.2, "anticipate"), (T_CADA - 0.2, T_COMO2 - 0.2, "needs"),
          (T_COMO2 - 0.2, T_PORQUE - 0.2, "evolve"), (T_PORQUE - 0.2, T_BUILD + 0.1, "closer"), (T_BUILD + 0.1, DUR, "outro")]
TITLES = {"anticipate": "ANTICIPARSE", "needs": "CADA ZONA, UNA OPORTUNIDAD", "evolve": "¿CÓMO EVOLUCIONARÁN?", "closer": "ACERCAR LA CIUDAD"}


# ---------------------------------------------------------------- hook: signature eyes
def s_hook(cv, t, a):
    up = 0
    for i, sg in enumerate((-1, 1)):
        e = ease(prog(t, 0.05 + i * 0.08, 0.3))
        bl = 1 - 0.9 * math.exp(-((t - 1.15) / 0.06) ** 2)          # quick blink
        ex = W / 2 + sg * 150; ey = 560
        hh = 110 * e * bl
        cv.drawOval(skia.Rect.MakeXYWH(ex - 120, ey - hh, 240, 2 * hh + 0.1), P(WHITE, a))
        cv.drawOval(skia.Rect.MakeXYWH(ex - 120, ey - hh, 240, 2 * hh + 0.1), P(INK, a, stroke=10))
        if hh > 20:
            lx = 40 * math.sin(t * 3.2) if t < 1.0 else 40 * math.sin(3.2) * (1 - ease(prog(t, 1.0, 0.3)))
            cv.save(); cv.clipRRect(skia.RRect.MakeOval(skia.Rect.MakeXYWH(ex - 120, ey - hh, 240, 2 * hh)))
            cv.drawCircle(ex + lx, ey + 8, 58, P(NAVY, a)); cv.drawCircle(ex + lx, ey + 8, 28, P(INK, a))
            cv.drawCircle(ex + lx + 20, ey - 14, 13, P(WHITE, a)); cv.restore()
    k1 = ease(prog(t, 0.15, 0.35)); k2 = ease(prog(t, wt("desarrolladores", 1, 1.2) - 0.05, 0.35))
    cv.save(); s1 = 0.8 + 0.2 * back(k1); cv.translate(W / 2, 820); cv.scale(s1, s1)
    text(cv, "¡OJO ACÁ,", 0, 0, TT_XB, 110, INK, a * k1, "c"); cv.restore()
    cv.save(); s2 = 0.8 + 0.2 * back(k2); cv.translate(W / 2, 940); cv.scale(s2, s2)
    text(cv, "DESARROLLADORES!", 0, 0, TT_XB, 92, GOLD, a * k2, "c"); cv.restore()

# ---------------------------------------------------------------- scene 1: traffic map
VX = [160, 380, 600, 820, 960]; HY = [430, 610, 790, 970]
ROUTE = [(160, 970), (380, 970), (380, 790), (600, 790), (600, 610), (820, 610), (820, 430)]
CAR_COLS = [(90, 110, 140), (200, 200, 205), (120, 140, 170), (70, 75, 85), (180, 60, 60), (230, 230, 230)]
def level_at(t):
    if t < T_DOS: return 1.0
    if t < T_TRES: return 1 + ease_io(prog(t, T_DOS, 0.8))
    if t < T_CUATRO: return 2 + ease_io(prog(t, T_TRES, 0.8))
    return 3 + ease_io(prog(t, T_CUATRO, 0.8))

def house(cv, x, y, s, c_, a):
    cv.drawPath(path([(x - 34 * s, y - 6 * s), (x, y - 40 * s), (x + 34 * s, y - 6 * s)]), P(c_, a))
    rrect(cv, x - 26 * s, y - 8 * s, 52 * s, 42 * s, 4, P(c_, a)); rrect(cv, x - 8 * s, y + 10 * s, 16 * s, 24 * s, 3, P(WHITE, a))
def office(cv, x, y, s, c_, a):
    rrect(cv, x - 26 * s, y - 50 * s, 52 * s, 84 * s, 5, P(c_, a))
    for r in range(4):
        for cc in range(2): cv.drawRect(skia.Rect.MakeXYWH(x - 16 * s + cc * 20 * s, y - 40 * s + r * 18 * s, 12 * s, 10 * s), P(WHITE, a))

def route_point(k):
    segs = list(zip(ROUTE[:-1], ROUTE[1:])); L = [math.dist(a, b) for a, b in segs]; d = k * sum(L)
    for (a, b), l in zip(segs, L):
        if d <= l: f = d / l; return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        d -= l
    return ROUTE[-1]

def s_traffic(cv, t, u, a):
    lv = level_at(t); cong = clamp((lv - 1) / 3)
    # blocks + streets
    for i in range(len(VX) - 1):
        for j in range(len(HY) - 1):
            rrect(cv, VX[i] + 26, HY[j] + 26, VX[i + 1] - VX[i] - 52, HY[j + 1] - HY[j] - 52, 12, P(LIGHT_C, a))
    sc = mixc((236, 232, 222), (240, 200, 190), cong)
    for x in VX: cv.drawLine(x, 400, x, 1000, P(sc, a, stroke=36))
    for y in HY: cv.drawLine(130, y, 990, y, P(sc, a, stroke=36))
    # route (gold -> orange -> red as traffic grows)
    rc = mixc(GOLD, RED, cong)
    rp = skia.Path(); rp.moveTo(*ROUTE[0]); [rp.lineTo(*q) for q in ROUTE[1:]]
    cv.drawPath(rp, P(rc, a * 0.9, stroke=12))
    # traffic: more cars and slower as the level grows
    n = int(3 + 5 * lv); speed = 140 / lv ** 1.3
    for idx, x in enumerate(VX):
        for k in range(n):
            y = 400 + ((k * 610 / n + (t * speed * (1 if idx % 2 else -1))) % 600)
            rrect(cv, x - 8 + (8 if idx % 2 else -8), y - 13, 14, 26, 5, P(CAR_COLS[(k + idx) % 6], a))
    for idy, y in enumerate(HY):
        for k in range(n):
            x = 130 + ((k * 870 / n + (t * speed * (1 if idy % 2 else -1))) % 860)
            rrect(cv, x - 13, y - 7 + (8 if idy % 2 else -8), 26, 14, 5, P(CAR_COLS[(k + idy + 2) % 6], a))
    # our commute: a gold car crawling along the route
    pk = (t * 0.09 / lv) % 1.0
    x, y = route_point(pk); cv.drawCircle(x, y, 18, P(GOLD, a)); cv.drawCircle(x, y, 18, P(INK, a, stroke=4))
    house(cv, 160, 960, 1.1, NAVY, a); text(cv, "CASA", 160, 1035, I_XB, 22, NAVY, a, "c", track=0.08)
    office(cv, 820, 450, 1.1, NAVY, a); text(cv, "TRABAJO", 820, 395, I_XB, 22, NAVY, a, "c", track=0.08)
    # clock badge with the hours
    cx, cy, r = 880, 960, 86
    cv.drawCircle(cx, cy, r + 10, P(INK, 0.15 * a)); cv.drawCircle(cx, cy, r, P(WHITE, a)); cv.drawCircle(cx, cy, r, P(rc, a, stroke=8))
    ang = t * (1.2 + lv * 1.4)
    cv.drawLine(cx, cy - 28, cx + 46 * math.sin(ang), cy - 28 - 46 * math.cos(ang), P(INK, 0.25 * a, stroke=4))
    hrs = 4 if t >= T_CUATRO else 3 if t >= T_TRES else 2 if t >= T_DOS else 1
    pop = back(prog(t, [0, T_HOUR1, T_DOS, T_TRES, T_CUATRO][hrs], 0.4)) if t > T_HOUR1 else back(prog(t, T_HOUR1, 0.4))
    cv.save(); cv.translate(cx, cy + 24); cv.scale(pop, pop)
    text(cv, f"{hrs} H", 0, 0, TT_XB, 64, rc, a, "c"); cv.restore()
    # hypothetical scenario tag
    rrect(cv, 105, 345, 330, 46, 23, P(INK, 0.85 * a)); text(cv, "ESCENARIO HIPOTÉTICO", 270, 376, I_XB, 20, WHITE, a, "c", track=0.08)

def traffic_title(cv, t):
    a = ease(prog(t, max(0.15, T_SI - 0.2), 0.5)) * (1 - ease(prog(t, T_COMO - 0.5, 0.4)))
    text(cv, "¿Qué pasará con el tráfico", W / 2, 230 + (1 - a) * 20, TT_XB, 58, INK, a, "c")
    text(cv, "en los próximos años?", W / 2, 300 + (1 - a) * 20, TT_XB, 58, GOLD, a, "c")

# ---------------------------------------------------------------- scene 2: anticipate (timeline)
def s_anticipate(cv, t, u, a):
    marks = [("HOY", 0.0), ("+5 AÑOS", 0.8), ("+10 AÑOS", 1.6)]
    y0 = 860
    g = ease_io(prog(u, 0.1, 1.2))
    cv.drawLine(130, y0, 130 + 820 * g, y0, P(INK, a, stroke=6))
    if g > 0.98: cv.drawPath(path([(960, y0), (935, y0 - 16), (935, y0 + 16)]), P(INK, a))
    for i, (lab, d) in enumerate(marks):
        k = back(prog(u, 0.3 + d, 0.45))
        if k <= 0: continue
        x = 220 + i * 300
        cv.drawCircle(x, y0, 14 * k, P(GOLD, a))
        text(cv, lab, x, y0 + 60, I_XB, 26, INK, a * clamp(k), "c", track=0.06)
        # city growing denser and traffic bar growing (hypothetical)
        nb = 3 + i * 3
        for b in range(nb):
            hh = 40 + ((b * 37 + i * 11) % 5) * 22 + i * 18
            bx = x - 110 + (b % 6) * 38; by = y0 - 40 - (b // 6) * 0
            rrect(cv, bx, by - hh * clamp(k), 30, hh * clamp(k), 4, P(mixc(NAVY, INK, b / nb), a * 0.85))
        tb = clamp(k) * (0.3 + 0.35 * i)
        rrect(cv, x - 110, 560, 220, 26, 13, P(LIGHT_C, a)); rrect(cv, x - 110, 560, 220 * tb, 26, 13, P(mixc(GOLD, RED, i / 2), a))
        text(cv, "TRÁFICO", x, 545, I_XB, 18, GREY, a * clamp(k), "c", track=0.1)
    text(cv, "Escenarios ilustrativos", W / 2, 1040, I_M, 24, GREY, a * ease(prog(u, 1.8, 0.5)), "c")

# ---------------------------------------------------------------- scene 3: needs around a neighbourhood
def ic_cart(cv, x, y, a, c_):
    cv.drawPath(path([(x - 28, y - 18), (x + 24, y - 18), (x + 16, y + 8), (x - 20, y + 8)]), P(c_, a))
    cv.drawLine(x - 40, y - 28, x - 28, y - 18, P(c_, a, stroke=6)); cv.drawCircle(x - 14, y + 20, 7, P(c_, a)); cv.drawCircle(x + 10, y + 20, 7, P(c_, a))
def ic_health(cv, x, y, a, c_):
    rrect(cv, x - 10, y - 32, 20, 64, 5, P(c_, a)); rrect(cv, x - 32, y - 10, 64, 20, 5, P(c_, a))
def ic_edu(cv, x, y, a, c_):
    cv.drawPath(path([(x - 36, y - 6), (x, y - 26), (x + 36, y - 6), (x, y + 14)]), P(c_, a)); rrect(cv, x - 20, y + 2, 40, 22, 6, P(c_, a))
    cv.drawLine(x + 30, y - 6, x + 30, y + 22, P(c_, a, stroke=4))
def ic_shop(cv, x, y, a, c_):
    rrect(cv, x - 34, y - 8, 68, 40, 4, P(c_, a))
    for k in range(4): cv.drawPath(path([(x - 36 + k * 18, y - 30), (x - 18 + k * 18, y - 30), (x - 18 + k * 18, y - 10), (x - 36 + k * 18, y - 10)]), P(GOLD if k % 2 else c_, a))
    rrect(cv, x - 8, y + 6, 16, 26, 3, P(WHITE, a))
def ic_fun(cv, x, y, a, c_):
    pts = [(x + 32 * math.cos(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45), y - 32 * math.sin(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
    cv.drawPath(path(pts), P(c_, a))
def ic_work(cv, x, y, a, c_):
    rrect(cv, x - 34, y - 16, 68, 46, 8, P(c_, a)); rrect(cv, x - 14, y - 28, 28, 16, 5, P(c_, a, stroke=5)); cv.drawLine(x - 34, y + 2, x + 34, y + 2, P(WHITE, a, stroke=3))
NEEDS = [("SUPERMERCADOS", "supermercados", ic_cart), ("SALUD", "salud", ic_health), ("EDUCACIÓN", "educaci", ic_edu),
         ("COMERCIO", "comercio", ic_shop), ("ENTRETENIMIENTO", "entretenimiento", ic_fun), ("TRABAJO", "trabajo", ic_work)]

def s_needs(cv, t, u, a):
    cx, cy, R = W / 2, 720, 270
    ring = ease_io(prog(u, 0.2, 1.0))
    p = P(GOLD, a, stroke=5); p.setPathEffect(skia.DashPathEffect.Make([20, 14], -t * 30))
    cv.drawArc(skia.Rect.MakeXYWH(cx - R, cy - R, 2 * R, 2 * R), -90, 360 * ring, False, p)
    for k in range(3):                      # homes in the centre
        house(cv, cx - 70 + k * 70, cy + 10 - (k % 2) * 30, 0.9, NAVY, a * ease(prog(u, 0.1 + k * 0.1, 0.4)))
    text(cv, "VIVIENDA", cx, cy + 80, I_XB, 22, NAVY, a * ease(prog(u, 0.4, 0.4)), "c", track=0.1)
    t_nec = wt("necesidades", 1, T_CADA + 3.5)
    for i in range(6):        # empty slots waiting to be filled
        ph = ease(prog(t, t_nec + i * 0.08, 0.4))
        if ph <= 0: continue
        ang = -math.pi / 2 + i * 2 * math.pi / 6
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        pp = P(GREY, 0.6 * a * ph, stroke=4); pp.setPathEffect(skia.DashPathEffect.Make([10, 8], 0)); cv.drawCircle(x, y, 56, pp)
        text(cv, "?", x, y + 18, TT_XB, 52, GREY, 0.5 * a * ph, "c")
    t_op = wt("oportunidad", 1, T_CADA + 1.8)
    op = ease(prog(t, t_op, 0.4)) * (1 - ease(prog(t, t_nec + 0.2, 0.4)))
    if op > 0:
        rrect(cv, cx - 190, cy - 200, 380, 60, 30, P(GOLD, a * op)); text(cv, "OPORTUNIDAD", cx, cy - 158, TT_XB, 34, INK, a * op, "c", track=0.06)
    for i, (lab, word, fn) in enumerate(NEEDS):
        ts = wt(word, 1, T_CADA + 5.5 + i * 0.6)
        k = back(prog(t, ts - 0.05, 0.4))
        if k <= 0: continue
        ang = -math.pi / 2 + i * 2 * math.pi / 6
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        cv.drawLine(cx, cy, cx + (x - cx) * clamp(k) * 0.78, cy + (y - cy) * clamp(k) * 0.78, P(GOLD, 0.5 * a, stroke=3))
        cv.save(); cv.translate(x, y); cv.scale(k, k)
        cv.drawCircle(0, 0, 62, P(WHITE, a)); cv.drawCircle(0, 0, 62, P(GOLD, a, stroke=5)); fn(cv, 0, 0, a, INK)
        cv.restore()
        ly = y + 96 if y > cy - 10 else y - 78
        text(cv, lab, x, ly, I_XB, 20, INK, a * clamp(k), "c", track=0.06)

# ---------------------------------------------------------------- scene 4: needs evolve
def s_evolve(cv, t, u, a):
    rows = [("SUPERMERCADOS", 0.45, 0.70), ("SALUD", 0.40, 0.85), ("EDUCACIÓN", 0.50, 0.75), ("COMERCIO", 0.55, 0.80),
            ("ENTRETENIMIENTO", 0.35, 0.65), ("TRABAJO CERCANO", 0.30, 0.90)]
    text(cv, "HOY", 640, 430, I_XB, 22, GREY, a, "c", track=0.1); text(cv, "FUTURO", 880, 430, I_XB, 22, GOLD, a, "c", track=0.1)
    for i, (lab, now, fut) in enumerate(rows):
        y = 470 + i * 92
        k = ease(prog(u, 0.2 + i * 0.12, 0.4))
        text(cv, lab, 120, y + 40, I_XB, 26, INK, a * k, track=0.04)
        rrect(cv, 520, y + 16, 460, 34, 17, P(LIGHT_C, a * k))
        g1 = ease_io(prog(u, 0.4 + i * 0.12, 0.8)); g2 = ease_io(prog(u, 2.2 + i * 0.15, 1.2))
        fw = 460 * lerp(now, fut, g2)
        rrect(cv, 520, y + 16, fw * g1, 34, 17, P(mixc(TEAL, GOLD, g2), a * k))
    text(cv, "Ilustrativo: cada zona cambia distinto", W / 2, 1040, I_M, 24, GREY, a * ease(prog(u, 2.6, 0.5)), "c")

# ---------------------------------------------------------------- scene 5: build more vs bring the city closer
def iso(x, y, z, cx, cy, s=1.0): return cx + (x - y) * 0.866 * s, cy + (x + y) * 0.5 * s - z * s
def iso_box(cv, x, y, w, d, h, cx, cy, top, left, right, a, s=1.0, z0=0):
    pts = lambda q: [iso(*p, cx, cy, s) for p in q]
    lf = pts([(x, y + d, z0), (x + w, y + d, z0), (x + w, y + d, z0 + h), (x, y + d, z0 + h)])
    rf = pts([(x + w, y, z0), (x + w, y + d, z0), (x + w, y + d, z0 + h), (x + w, y, z0 + h)])
    tp = pts([(x, y, z0 + h), (x + w, y, z0 + h), (x + w, y + d, z0 + h), (x, y + d, z0 + h)])
    for f, c_ in ((lf, left), (rf, right), (tp, top)):
        cv.drawPath(path(f), P(c_, a)); cv.drawPath(path(f), P(INK, 0.25 * a, stroke=2))

T_CONS = wt("construir", 1, 32.6); T_ACER = wt("acercar", 1, 34.3)
def tree(cv, x, y, r, a):
    cv.drawLine(x, y, x, y - r * 0.9, P((120, 95, 70), a, stroke=4)); cv.drawCircle(x, y - r * 1.2, r, P((92, 156, 96), a))
    cv.drawCircle(x - r * 0.3, y - r * 1.45, r * 0.45, P((128, 186, 120), 0.8 * a))
def badge(cv, x, y, ic, a, sc=0.62):
    if a <= 0: return
    k = back(min(1, a)) if a < 1 else 1
    cv.drawLine(x, y + 34, x, y + 70, P(GOLD, a, stroke=3))
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    cv.drawCircle(0, 0, 38, P(WHITE, a)); cv.drawCircle(0, 0, 38, P(GOLD, a, stroke=5))
    cv.save(); cv.scale(sc, sc); ic(cv, 0, 0, a, INK); cv.restore(); cv.restore()
def windows(cv, x, y, w, d, h, z0, cx, cy, s, a, col=(255, 214, 140), step=34):
    for r in range(int((h - 20) / step)):
        for k in range(int(w / 34)):
            z = z0 + 16 + r * step
            q = [iso(x + 10 + k * 34, y + d, z, cx, cy, s), iso(x + 28 + k * 34, y + d, z, cx, cy, s),
                 iso(x + 28 + k * 34, y + d, z + 16, cx, cy, s), iso(x + 10 + k * 34, y + d, z + 16, cx, cy, s)]
            cv.drawPath(path(q), P(col, 0.9 * a))
        for k in range(int(d / 34)):
            z = z0 + 16 + r * step
            q = [iso(x + w, y + 10 + k * 34, z, cx, cy, s), iso(x + w, y + 28 + k * 34, z, cx, cy, s),
                 iso(x + w, y + 28 + k * 34, z + 16, cx, cy, s), iso(x + w, y + 10 + k * 34, z + 16, cx, cy, s)]
            cv.drawPath(path(q), P(col, 0.55 * a))

def s_closer(cv, t, u, a):
    """A whole walkable neighbourhood: housing first ("construir más"), then every daily need lands around it."""
    zoom = 0.98 + 0.04 * ease_io(clamp(u / 7.5))
    cv.save(); cv.translate(W / 2, 760); cv.scale(zoom, zoom); cv.translate(-W / 2, -760)
    cx, cy, s = W / 2, 575, 0.79
    g0 = ease(prog(t, T_PORQUE, 0.6)) * a
    # ground plate + streets
    plate = [iso(*p, 0, cx, cy, s) for p in ((-20, -20), (620, -20), (620, 620), (-20, 620))]
    cv.drawPath(path(plate), P((236, 230, 216), g0))
    side = [iso(-20, 620, 0, cx, cy, s), iso(620, 620, 0, cx, cy, s), iso(620, 620, -18, cx, cy, s), iso(-20, 620, -18, cx, cy, s)]
    cv.drawPath(path(side), P((205, 196, 178), g0))
    side2 = [iso(620, -20, 0, cx, cy, s), iso(620, 620, 0, cx, cy, s), iso(620, 620, -18, cx, cy, s), iso(620, -20, -18, cx, cy, s)]
    cv.drawPath(path(side2), P((190, 180, 160), g0))
    for (x0, y0, x1, y1) in ((-20, 280, 620, 340), (280, -20, 340, 620)):
        q = [iso(x0, y0, 0, cx, cy, s), iso(x1, y0, 0, cx, cy, s), iso(x1, y1, 0, cx, cy, s), iso(x0, y1, 0, cx, cy, s)]
        cv.drawPath(path(q), P((200, 200, 204), g0))
    dp = P(WHITE, g0 * 0.9, stroke=3); dp.setPathEffect(skia.DashPathEffect.Make([14, 12], 0))
    cv.drawLine(*iso(-20, 310, 0, cx, cy, s), *iso(620, 310, 0, cx, cy, s), dp)
    cv.drawLine(*iso(310, -20, 0, cx, cy, s), *iso(310, 620, 0, cx, cy, s), dp)
    G = lambda d: ease(prog(t, T_SINO + d, 0.45)) * a       # services after "sino"
    H = lambda d: clamp(ease_io(prog(t, T_PORQUE + 0.5 + d * 3, 0.9)))  # housing grows on "construir más"
    # park + plaza (front quadrant)
    pk = G(0.75)
    q = [iso(*p, 2, cx, cy, s) for p in ((360, 440), (600, 440), (600, 600), (360, 600))]
    cv.drawPath(path(q), P((160, 206, 150), pk))
    # items: (x, y, w, d, h, z0, colors, icon, delay, kind)
    HOUS = (246, 240, 230), NAVY, NAVY2
    items = [
        (40, 40, 110, 110, 160, 0, ((232, 238, 246), (120, 142, 174), (98, 118, 150)), ic_work, 0.45, "svc"),   # offices
        (180, 170, 80, 80, 70, 0, ((250, 250, 250), (226, 232, 236), (200, 208, 214)), ic_health, 0.30, "svc"),  # clinic
        (380, 40, 100, 100, 250, 0, HOUS, None, 0.0, "house"),
        (380, 180, 190, 80, 48, 0, ((240, 232, 214), GOLD, (196, 146, 66)), ic_cart, 0.0, "svc"),               # supermarket
        (40, 380, 100, 100, 260, 0, HOUS, None, 0.15, "house"),
        (170, 370, 100, 190, 52, 0, ((244, 236, 222), (214, 120, 90), (184, 98, 72)), ic_edu, 0.15, "svc"),     # school
        (380, 360, 160, 70, 46, 0, ((240, 232, 214), GOLD, (196, 146, 66)), ic_shop, 0.6, "svc"),               # shops podium
        (400, 360, 90, 70, 190, 46, HOUS, None, 0.3, "house"),                                                  # housing over shops
    ]
    items.sort(key=lambda it: it[0] + it[2] / 2 + it[1] + it[3] / 2)
    badges = []
    for (x, y, w, d, h, z0, (tc, lc, rc), ic, dl, kind) in items:
        if kind == "house":
            k = H(dl); hh = h * k; al = a * min(1, k * 4)
        else:
            k = G(dl); hh = h * (0.3 + 0.7 * k) if k > 0 else 0; al = k
        if al <= 0 or hh <= 1: continue
        iso_box(cv, x, y, w, d, hh, cx, cy, tc, lc, rc, al, s, z0=z0)
        windows(cv, x, y, w, d, hh, z0, cx, cy, s, al, step=38 if kind == "house" else 30)
        if ic is not None:
            bx_, by_ = iso(x + w / 2, y + d / 2, z0 + h, cx, cy, s)
            badges.append(((bx_, by_ + (62 if ic is ic_work else 0)), ic, G(dl + 0.15)))
    # trees in the park and along the streets
    for i, (tx, ty) in enumerate([(400, 470), (460, 520), (520, 470), (560, 560), (420, 570), (250, 250), (360, 260), (250, 360), (580, 360)]):
        px, py = iso(tx, ty, 0, cx, cy, s); tree(cv, px, py, 14 if i < 5 else 11, G(0.75 + i * 0.04))
    # fun / plaza badge over the park
    badges.append((iso(480, 520, 60, cx, cy, s), ic_fun, G(0.9)))
    # people walking short distances along the streets
    pa = ease(prog(t, T_ACER - 0.2, 0.5)) * a
    for i in range(14):
        ph = (t * 0.10 + i * 0.137) % 1.0
        if i % 2: x_, y_ = -10 + ph * 620, 292 + (i % 4) * 9
        else: x_, y_ = 292 + (i % 4) * 9, -10 + ph * 620
        px, py = iso(x_, y_, 0, cx, cy, s)
        cv.drawCircle(px, py - 9, 6, P(GOLD if i % 3 == 0 else INK, pa)); cv.drawCircle(px, py - 18, 4, P(SKIN_S, pa))
    # walkable radius
    rk = ease_io(prog(t, T_ACER, 1.0)) * a
    if rk > 0:
        ccx, ccy = iso(310, 310, 0, cx, cy, s); R = 330 * rk * s
        rp = P(GOLD, rk, stroke=5); rp.setPathEffect(skia.DashPathEffect.Make([18, 12], -t * 30))
        ov = skia.Rect.MakeLTRB(ccx - R * 1.2247, ccy - R * 0.7071, ccx + R * 1.2247, ccy + R * 0.7071)
        cv.drawOval(ov, P(GOLD, 0.07 * rk)); cv.drawOval(ov, rp)
        cv.drawCircle(ccx, ccy, 10, P(GOLD, rk)); cv.drawCircle(ccx, ccy, 18, P(GOLD, 0.3 * rk, stroke=3))
    for (bx, by), ic, ba in badges: badge(cv, bx, by - 70, ic, ba * a)
    cv.restore()
    # headline chip: CONSTRUIR MÁS (grey) -> TODO A DISTANCIA CAMINABLE (gold)
    c1 = ease(prog(t, T_CONS, 0.35)) * (1 - ease(prog(t, T_SINO, 0.3))) * a
    if c1 > 0:
        rrect(cv, W / 2 - 200, 370, 400, 62, 31, P(GREY, c1)); text(cv, "CONSTRUIR MÁS", W / 2, 412, I_XB, 28, WHITE, c1, "c", track=0.06)
    c2 = ease(prog(t, T_ACER, 0.4)) * a
    if c2 > 0:
        rrect(cv, W / 2 - 330, 370 + (1 - c2) * 10, 660, 62, 31, P(GOLD, c2))
        text(cv, "TODO A DISTANCIA CAMINABLE", W / 2, 412 + (1 - c2) * 10, I_XB, 28, INK, c2, "c", track=0.04)

# ---------------------------------------------------------------- outro
def s_outro(cv, t, u, a):
    k = prog(t, T_BUILD + 0.2, 0.7)
    if k > 0:
        sc = 0.7 + 0.3 * back(k)
        cv.save(); cv.translate(W / 2, 520); cv.scale(sc, sc); draw_logo(cv, 0, 0, 720, ease(k)); cv.restore()
    t_dis = wt("diseñamos", 1, T_BUILD + 1.4)
    c1 = ease(prog(t, t_dis - 0.1, 0.45))
    text(cv, "Diseñamos pensando", W / 2, 850 + (1 - c1) * 16, TT_XB, 64, INK, c1, "c")
    text(cv, "en el futuro.", W / 2, 930 + (1 - c1) * 16, TT_XB, 64, GOLD, c1, "c")
    c2 = ease(prog(t, t_dis + 1.0, 0.5))
    if c2 > 0:
        rrect(cv, W / 2 - 250, 980 + (1 - c2) * 16, 500, 76, 38, P(GOLD, c2))
        text(cv, "www.bcarqstudio.com", W / 2, 1030 + (1 - c2) * 16, I_XB, 34, INK, c2, "c", track=0.04)

FN = {"traffic": s_traffic, "anticipate": s_anticipate, "needs": s_needs, "evolve": s_evolve, "closer": s_closer}
def frame(t):
    s = skia.Surface(W, H); cv = s.getCanvas()
    background(cv, t)
    card(cv, ease(prog(t, 0.0 if T_SI < 1 else T_SI - 0.35, 0.35)) * (1 - ease(prog(t, T_BUILD - 0.1, 0.35))))
    for i, (s0, e0, key) in enumerate(SCENES):
        if not (s0 - 0.4 <= t < e0 + 0.4): continue
        fin = (ease(prog(t, s0 - 0.15, 0.35)) if SCENES[i - 1][2] != "hook" else ease(prog(t, s0 + 0.1, 0.3))) if i > 0 else 1.0
        fout = (1 - ease(prog(t, e0 - 0.2, 0.35))) if (i < len(SCENES) - 1 and key != "hook") else 1.0
        if key == "hook": fout = 1 - ease(prog(t, e0 - 0.3, 0.3))
        a = fin * fout
        if a <= 0: continue
        if key == "outro": s_outro(cv, t, t - s0, a); continue
        if key == "hook": s_hook(cv, t, a); continue
        cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(CARD, 46, 46))
        FN[key](cv, t, t - s0, a)
        cv.restore()
        if key in TITLES:
            ta = ease(prog(t, s0 + 0.1, 0.4)) * fout
            text(cv, TITLES[key], W / 2, 280 + (1 - ta) * 20, TT_XB, 54, GOLD, ta, "c", track=0.03)
    traffic_title(cv, t)
    blinks = [b for b in (2.9, 6.1, 10.3, 14.8, 19.6, 24.4, 28.9, 33.2, 37.5) if abs(b - WINK) > 0.6]
    character(cv, t, MOUTH(t), blinks=blinks, winks=(WINK,), tilt_window=(T_BUILD, T_BUILD + 2.6))
    SUBS.draw(cv, t)
    return s

def main():
    if "--times" in args: print(T_SI, T_COMO, T_CADA, T_COMO2, T_PORQUE, T_BUILD, DUR); return
    if "--preview" in args:
        for t in [float(x) for x in args[args.index("--preview") + 1].split(",")]:
            frame(t).makeImageSnapshot().save(f"/home/user/work/r10/prev/f_{t:05.2f}.png", skia.kPNG)
        return
    out = [a for a in args if a.endswith(".mp4")][0]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)):
        enc.stdin.write(frame(n / FPS).makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType).tobytes())
    enc.stdin.close(); enc.wait()
    print(json.dumps({"wink": WINK, "dur": DUR}))

main()
