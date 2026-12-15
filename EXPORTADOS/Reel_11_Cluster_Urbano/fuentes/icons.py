import math, skia
from base10 import *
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
