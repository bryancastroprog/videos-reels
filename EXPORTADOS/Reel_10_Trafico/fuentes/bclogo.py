"""Vector rebuild of the Build & Create Studio logo (from the 636x636 reference)."""
import skia
F = "/home/user/work/fonts/"
LIGHT = skia.Typeface.MakeFromFile(F + "InterTight_300Light.ttf")
REG = skia.Typeface.MakeFromFile(F + "Inter_400Regular.ttf")

def _spaced(cv, s, x0, x1, y, tfc, size, paint):
    font = skia.Font(tfc, size); font.setSubpixel(True)
    ws = [font.measureText(ch) for ch in s]
    gap = (x1 - x0 - sum(ws)) / max(1, len(s) - 1)
    x = x0
    for ch, w in zip(s, ws):
        cv.drawString(ch, x, y, font, paint); x += w + gap

def draw_bc_logo(cv, cx, cy, width, rgb=(20, 20, 20), a=1.0, with_text=True):
    s = width / 620.0
    cv.save(); cv.translate(cx, cy); cv.scale(s, s); cv.translate(-315, -(318 if with_text else 248))
    col = skia.Color(rgb[0], rgb[1], rgb[2], int(255 * a))
    st = skia.Paint(AntiAlias=True, Color=col, Style=skia.Paint.kStroke_Style, StrokeWidth=12,
                    StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    fill = skia.Paint(AntiAlias=True, Color=col)
    b = skia.Path()
    b.moveTo(12, 160); b.lineTo(255, 160)
    b.cubicTo(285, 160, 304, 178, 304, 204); b.cubicTo(304, 230, 285, 248, 255, 248)
    b.lineTo(8, 248)
    b.moveTo(255, 248); b.cubicTo(285, 248, 304, 268, 304, 292); b.cubicTo(304, 318, 285, 336, 255, 336)
    b.lineTo(12, 336)
    cv.drawPath(b, st)
    cv.drawCircle(60, 206, 12, fill); cv.drawCircle(60, 292, 12, fill)
    c = skia.Path()
    c.moveTo(626, 160); c.lineTo(384, 160)
    c.cubicTo(356, 160, 336, 180, 336, 208); c.lineTo(336, 288)
    c.cubicTo(336, 316, 356, 336, 384, 336); c.lineTo(626, 336)
    cv.drawPath(c, st)
    if with_text:
        _spaced(cv, "STUDIO", 10, 625, 436, LIGHT, 64, fill)
        _spaced(cv, "BUILD & CREATE STUDIO", 16, 616, 473, REG, 21, fill)
    cv.restore()
