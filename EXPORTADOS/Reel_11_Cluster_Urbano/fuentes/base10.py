"""Shared base for Build and Create Studio animated reels: palette, helpers, the original 2D mascot,
background/card, title chips, mouth envelope and word-level subtitles. (Rebuilt from the Reel 04-09 code.)"""
import math, json, wave
import numpy as np
import skia
import sys
sys.path.insert(0, "/home/user/work")
from bclogo import draw_bc_logo

W, H, FPS = 1080, 1920, 30
F = "/home/user/work/fonts/"
def tf(n): return skia.Typeface.MakeFromFile(F + n)
TT_XB = tf("InterTight_800ExtraBold.ttf"); TT_L = tf("InterTight_300Light.ttf")
I_XB = tf("Inter_800ExtraBold.ttf"); I_SB = tf("Inter_600SemiBold.ttf"); I_M = tf("Inter_500Medium.ttf")

IVORY = (244, 239, 230); INK = (24, 26, 33); GOLD = (217, 165, 76); TEAL = (64, 170, 170); SKY = (150, 205, 230)
NAVY = (38, 50, 79); NAVY2 = (30, 42, 68); SKIN = (241, 196, 160); SKIN_S = (222, 166, 128); HAIR = (176, 122, 69)
BEARD = (160, 101, 58); WHITE = (255, 255, 255); RED = (224, 96, 74); GREEN = (96, 190, 120); GREY = (120, 126, 138)
LIGHT_C = (226, 220, 208); ORANGE = (236, 146, 64)

def col(c, a=1.0): return skia.Color(c[0], c[1], c[2], int(max(0, min(1, a)) * 255))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c1 = 1.6; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, t0, d): return clamp((t - t0) / d)
def lerp(a, b, k): return a + (b - a) * k
def mixc(c1, c2, k): return tuple(int(lerp(c1[i], c2[i], clamp(k))) for i in range(3))

def P(c, a=1.0, stroke=0):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def rrect(cv, x, y, w, h, r, paint): cv.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, paint)
def tw(s, f, size, track=0.0): return skia.Font(f, size).measureText(s) + track * size * max(0, len(s) - 1)
def text(cv, s, x, y, f, size, c, a=1.0, align="l", track=0.0):
    if a <= 0: return
    font = skia.Font(f, size); font.setSubpixel(True)
    w = tw(s, f, size, track)
    if align == "c": x -= w / 2
    elif align == "r": x -= w
    p = P(c, a)
    if track == 0: cv.drawString(s, x, y, font, p)
    else:
        for ch in s: cv.drawString(ch, x, y, font, p); x += font.measureText(ch) + track * size
def path(points, close=True):
    p = skia.Path(); p.moveTo(*points[0])
    for q in points[1:]: p.lineTo(*q)
    if close: p.close()
    return p

# ---------------------------------------------------------------- mouth envelope
class Mouth:
    def __init__(self, speech_windows):
        self.env = None; self.speech = speech_windows
    def load(self, wav):
        w = wave.open(wav); sr = w.getframerate(); ch = w.getnchannels()
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
        if ch > 1: a = a.reshape(-1, ch).mean(1)
        hop = sr // FPS; n = len(a) // hop
        rms = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
        rms = rms / (np.percentile(rms, 95) + 1e-6)
        self.env = np.clip((rms - 0.12) / 0.75, 0, 1)
    def __call__(self, t):
        if self.env is not None:
            i = int(t * FPS); return float(self.env[i]) if i < len(self.env) else 0.0
        for s, e in self.speech:
            if s <= t <= e:
                v = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 5.7) * math.sin(t * 2 * math.pi * 1.3 + 1.1)
                return abs(v) ** 0.8 * min(1, (t - s) / 0.08, (e - t) / 0.08)
        return 0.0

# ---------------------------------------------------------------- the original mascot
def character(cv, t, m, blinks=(), winks=(), tilt_window=None, arm_window=None):
    talk = m
    pop = back(prog(t, 0.0, 0.5))
    bob = math.sin(t * 2.1) * 6 + talk * 6
    tilt = math.sin(t * 1.3) * 1.6
    if tilt_window:
        a0, a1 = tilt_window
        tilt += (3.5 if a0 < t < a1 else 0) * ease_io(min(prog(t, a0, 0.4), 1 - prog(t, a1 - 0.4, 0.4)))
    cx, base = W / 2, H + 110
    cv.save()
    cv.translate(cx, base + (1 - pop) * 500)
    cv.scale(0.8, 0.8)
    body = skia.Path()
    body.moveTo(-330, 0); body.cubicTo(-330, -260, -230, -360, -120, -390); body.lineTo(120, -390)
    body.cubicTo(230, -360, 330, -260, 330, 0); body.close()
    cv.drawPath(body, P(NAVY))
    cv.drawPath(path([(-115, -392), (115, -392), (70, 0), (-70, 0)]), P(NAVY2))
    for s in (-1, 1):
        cv.drawPath(path([(s * 118, -392), (s * 40, -250), (s * 95, -150), (s * 150, -360)]), P((48, 62, 96)))
    rrect(cv, 45, -250, 34, 22, 6, P((210, 214, 220)))          # mic clip
    if arm_window:
        a0, a1 = arm_window
        arm = ease_io(prog(t, a0, 0.4)) * (1 - ease_io(prog(t, a1, 0.4)))
        if arm > 0:
            sx, sy = 250, -300; ang = math.radians(180 - 145 * arm); L = 330
            dx, dy = math.sin(ang), -math.cos(ang)
            hx, hy = sx + L * dx, sy + L * dy
            cv.drawLine(sx, sy, hx, hy, P(NAVY, stroke=92))
            cv.drawCircle(hx, hy, 40, P(SKIN))
            cv.drawLine(hx, hy, hx + 75 * dx, hy + 75 * dy, P(SKIN, stroke=24))
            cv.drawLine(hx, hy, hx + 34 * dy * -1 + 10 * dx, hy + 34 * dx + 10 * dy, P(SKIN_S, stroke=22))
    cv.translate(0, -390 + bob)
    cv.rotate(tilt)
    rrect(cv, -55, -90, 110, 120, 30, P(SKIN_S))
    for s in (-1, 1):
        cv.drawOval(skia.Rect.MakeXYWH(s * 165 - 28, -330, 56, 90), P(SKIN_S))
    face = skia.Path(); face.addRoundRect(skia.Rect.MakeXYWH(-165, -480, 330, 420), 150, 150)
    cv.drawPath(face, P(SKIN))
    jaw = 18 * m
    beard = skia.Path()
    beard.moveTo(-165, -290); beard.cubicTo(-165, -150 + jaw, -100, -45 + jaw, 0, -42 + jaw)
    beard.cubicTo(100, -45 + jaw, 165, -150 + jaw, 165, -290)
    beard.cubicTo(150, -230, 120, -205, 80, -205); beard.lineTo(-80, -205); beard.cubicTo(-120, -205, -150, -230, -165, -290)
    beard.close()
    cv.drawPath(beard, P(BEARD))
    hair = skia.Path()
    hair.moveTo(-170, -330); hair.cubicTo(-185, -470, -120, -560, 0, -560)
    hair.cubicTo(110, -575, 190, -520, 175, -330); hair.cubicTo(165, -400, 120, -455, 40, -455)
    hair.cubicTo(-40, -470, -120, -440, -170, -330); hair.close()
    cv.drawPath(hair, P(HAIR))
    cv.drawPath(path([(-60, -555), (30, -600), (120, -560), (40, -520)]), P(HAIR))
    lift = 10 * talk
    for s in (-1, 1):
        cv.drawLine(s * 105, -390 - lift + s * -4, s * 40, -398 - lift, P(BEARD, stroke=16))
    blink = 1.0
    for bt in blinks:
        if bt <= t <= bt + 0.16: blink = abs((t - bt) / 0.08 - 1)
    wink = 1.0
    for wt in winks:
        wink = min(wink, 1 - ease_io(min(prog(t, wt, 0.12), 1 - prog(t, wt + 0.4, 0.12))))
    for s in (-1, 1):
        k = max(0.08, blink * (wink if s == 1 else 1))
        cv.drawOval(skia.Rect.MakeXYWH(s * 72 - 30, -360 - 24 * k, 60, 48 * k + 0.5), P(WHITE))
        if k > 0.3:
            look = math.sin(t * 0.7) * 5
            cv.drawCircle(s * 72 + look, -358, 15, P((50, 70, 95)))
            cv.drawCircle(s * 72 + look + 5, -364, 5, P(WHITE))
    cv.drawPath(path([(0, -330), (-20, -262), (12, -258)], close=False), P(SKIN_S, stroke=8))
    must = skia.Path(); must.moveTo(-70, -215); must.cubicTo(-40, -245, 40, -245, 70, -215); must.cubicTo(40, -228, -40, -228, -70, -215)
    cv.drawPath(must, P(BEARD)); cv.drawPath(must, P((140, 86, 48), stroke=10))
    mw = 62 + 10 * m; mh = 6 + 58 * m
    mouth = skia.Rect.MakeXYWH(-mw / 2, -212, mw, mh)
    cv.drawRoundRect(mouth, mw / 2, min(mh / 2, mw / 2), P((92, 38, 40)))
    if m > 0.25:
        cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(mouth, mw / 2, min(mh / 2, mw / 2)))
        cv.drawRect(skia.Rect.MakeXYWH(-mw / 2, -212, mw, 13), P(WHITE))
        cv.drawOval(skia.Rect.MakeXYWH(-22, -212 + mh - 22, 44, 30), P((214, 104, 104)))
        cv.restore()
    cv.restore()

# ---------------------------------------------------------------- background, card, chips
def background(cv, t):
    cv.clear(col(IVORY))
    gp = P(INK, 0.05, stroke=1.5); off = (t * 12) % 60
    for x in range(-60, W + 60, 60): cv.drawLine(x + off, 0, x + off, H, gp)
    for y in range(0, H + 60, 60): cv.drawLine(0, y, W, y, gp)

CARD = skia.Rect.MakeXYWH(70, 330, W - 140, 760)
def card(cv, a):
    if a <= 0: return
    sh = skia.Paint(AntiAlias=True, Color=col(INK, 0.18 * a), ImageFilter=skia.ImageFilters.Blur(24, 24))
    cv.drawRoundRect(CARD.makeOffset(0, 18), 46, 46, sh)
    cv.drawRoundRect(CARD, 46, 46, P(WHITE, a))

def title_chip(cv, t, s0, num, title):
    a = ease(prog(t, s0 + 0.1, 0.4))
    if a <= 0: return
    y = 205 + (1 - a) * 30
    if num:
        text(cv, num, 90, y + 60, TT_XB, 92, GOLD, a)
        text(cv, title, 90 + tw(num, TT_XB, 92) + 26, y + 46, TT_XB, 54, INK, a, track=0.02)
    else:
        text(cv, title, W / 2, y + 52, TT_XB, 54, GOLD, a, "c", track=0.04)

# ---------------------------------------------------------------- subtitles
class Subs:
    def __init__(self, words, key=set(), window=(0, 1e9)):
        """words: list of dict(t=text, s=start, e=end)"""
        self.window = window
        ws = [dict(w, k=w["t"].strip("¡!¿?.,").lower() in key) for w in words]
        chunks = []; cur = []
        for i, w in enumerate(ws):
            cur.append(w); nx = ws[i + 1] if i + 1 < len(ws) else None
            if nx is None or len(cur) >= 3 or nx["s"] - w["e"] > 0.3 or sum(len(x["t"]) + 1 for x in cur) + len(nx["t"]) > 20:
                chunks.append(cur); cur = []
        self.chunks = [dict(words=c, s=c[0]["s"], e=(chunks[i + 1][0]["s"] if i + 1 < len(chunks) and chunks[i + 1][0]["s"] - c[-1]["e"] < 0.5
                                                  else c[-1]["e"] + 0.25)) for i, c in enumerate(chunks)]
    def draw(self, cv, t, y=1178):
        if not (self.window[0] <= t <= self.window[1]): return
        for c in self.chunks:
            if c["s"] - 0.05 <= t < c["e"]:
                a = clamp((t - c["s"] + 0.05) / 0.1) * clamp((c["e"] - t) / 0.08)
                size = 54; gap = tw(" ", I_XB, size)
                tot = sum(tw(w["t"], I_XB, size) for w in c["words"]) + gap * (len(c["words"]) - 1)
                rrect(cv, W / 2 - tot / 2 - 28, y - 52, tot + 56, 74, 22, P(INK, 0.88 * a))
                x = W / 2 - tot / 2
                for w in c["words"]:
                    spoken = t >= w["s"] - 0.03
                    text(cv, w["t"], x, y, I_XB, size, GOLD if w["k"] else WHITE, a * (1 if spoken else 0.55))
                    x += tw(w["t"], I_XB, size) + gap
                return

def script_words(lines):
    """placeholder word timing from the script: lines = [(start, end, text)]"""
    out = []
    for s, e, txt in lines:
        ws = txt.split(); weights = [len(w) + 2 for w in ws]; tot = sum(weights); t = s
        for w, wt in zip(ws, weights):
            d = (e - s) * wt / tot; out.append(dict(t=w.rstrip(".,"), s=t, e=t + d * 0.92)); t += d
    return out

def draw_logo(cv, cx, cy, size, a=1.0):
    if a > 0: draw_bc_logo(cv, cx, cy, size, INK, a)
