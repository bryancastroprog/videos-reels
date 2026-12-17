import numpy as np, wave, json, sys
src, wsrc, dst, wdst = sys.argv[1:5]
w = wave.open(src); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
W = json.load(open(wsrc))
h = int(0.01 * sr); d = np.array([20 * np.log10(np.sqrt(np.mean(x[i*h:(i+1)*h] ** 2)) + 1e-9) for i in range(len(x) // h)])
KEEP = 0.26
cuts = []   # (start_sec, end_sec) to remove
for i in range(len(W) - 1):
    a, b = W[i]["e"] - 0.15, W[i + 1]["s"] + 0.1
    if b - a < KEEP + 0.1: continue
    seg = d[int(a * 100):int(b * 100)]
    if len(seg) == 0: continue
    th = float(__import__("os").environ.get("TH", "-21"))
    best = (0, 0); j = 0
    while j < len(seg):
        if seg[j] < th:
            k = j
            while k < len(seg) and seg[k] < th: k += 1
            if k - j > best[1] - best[0]: best = (j, k)
            j = k
        else: j += 1
    L = (best[1] - best[0]) / 100
    if L > KEEP + 0.06:
        s0 = a + best[0] / 100 + KEEP / 2; s1 = a + best[1] / 100 - KEEP / 2
        cuts.append((round(s0, 3), round(s1, 3), W[i]["t"]))
for extra in sys.argv[5:]:   # manual cuts "a:b"
    p, q = map(float, extra.split(":")); cuts.append((p, q, "manual"))
cuts.sort()
for c in cuts: print(f"cut {c[0]:.2f}-{c[1]:.2f} ({c[1]-c[0]:.2f}s) after '{c[2]}'")
X = 0.02; n = int(X * sr); out = []; pos = 0
for s0, s1, _ in cuts:
    a = int(s0 * sr); b = int(s1 * sr)
    out.append(x[pos:a]); pos = b
    # crossfade join
    A = out[-1][-n:].copy(); B = x[b:b + n]
    out[-1] = out[-1][:-n]; out.append(A * np.linspace(1, 0, n) + B * np.linspace(0, 1, n)); pos = b + n
out.append(x[pos:]); y = np.concatenate(out)
with wave.open(dst, "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
def shift(t):
    s = 0
    for s0, s1, _ in cuts:
        if t >= s1: s += s1 - s0
        elif t > s0: s += t - s0
    return round(t - s, 3)
for w_ in W: w_["s"] = shift(w_["s"]); w_["e"] = shift(w_["e"])
json.dump(W, open(wdst, "w"), ensure_ascii=False)
print("dur", round(len(x) / sr, 2), "->", round(len(y) / sr, 2))
