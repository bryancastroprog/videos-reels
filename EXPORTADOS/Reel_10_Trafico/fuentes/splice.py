import json, numpy as np, wave
def rd(f):
    w = wave.open(f); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768, w.getframerate()
V, sr = rd("voz_final2.wav"); W = json.load(open("words_fixed2.json"))
def idx(pred, start=0):
    for i in range(start, len(W)):
        if pred(W[i]["t"]): return i
i1 = idx(lambda t: t == "Como"); i1e = idx(lambda t: t.startswith("realidad"), i1); n1 = i1e + 1
i2 = idx(lambda t: t == "Como", n1 + 1); i2e = idx(lambda t: t.startswith("años"), i2); n2 = i2e + 1
print(W[i1], W[i1e], W[n1], W[i2], W[i2e], W[n2])
def quiet(a, b):
    h = int(0.01 * sr); best = None
    for k in range(int(a * sr), int(b * sr) - h, h):
        e = np.mean(V[k:k + h] ** 2)
        if best is None or e < best[0]: best = (e, k / sr)
    return best[1]
# cut points: lowest energy just before phrase start and between phrase end and next word
a1 = quiet(W[i1]["s"] - 0.35, W[i1]["s"] + 0.02); b1 = quiet(W[i1e]["e"] - 0.05, W[n1]["s"] + 0.02)
a2 = quiet(W[i2]["s"] - 0.35, W[i2]["s"] + 0.02); b2 = quiet(W[i2e]["e"] - 0.05, W[n2]["s"] + 0.02)
print("cuts", a1, b1, a2, b2)
P1, _ = rd("p1.wav"); P2, _ = rd("p2.wav")
G1 = 0.10; G2 = 0.12   # small breaths around the inserted phrases
z = lambda s: np.zeros(int(s * sr), np.float32)
def fade(x, d=0.008):
    n = int(d * sr); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
parts = [fade(V[:int(a1 * sr)]), z(G1), P1, z(G1), fade(V[int(b1 * sr):int(a2 * sr)]), z(G2), P2, z(G2), fade(V[int(b2 * sr):])]
Y = np.concatenate(parts)
with wave.open("voz_final3.wav", "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(Y, -1, 1) * 32767).astype(np.int16).tobytes())
# words
w1 = json.load(open("p1_w.json")); w2 = json.load(open("p2_w.json"))
for w in w1:
    if w["t"] == "de": w["t"] = "a"
for w in w2:
    if w["t"].startswith("evolucionar"): w["t"] = "evolucionarán"
    if w["t"] == "años.": w["t"] = "años,"
off1 = a1 + G1; d1 = G1 + len(P1) / sr + G1 - (b1 - a1)
off2 = a2 + d1 + G2; d2 = G2 + len(P2) / sr + G2 - (b2 - a2)
out = W[:i1] + [dict(w, s=round(w["s"] + off1, 3), e=round(w["e"] + off1, 3)) for w in w1]
out += [dict(w, s=round(w["s"] + d1, 3), e=round(w["e"] + d1, 3)) for w in W[n1:i2]]
out += [dict(w, s=round(w["s"] + off2, 3), e=round(w["e"] + off2, 3)) for w in w2]
out += [dict(w, s=round(w["s"] + d1 + d2, 3), e=round(w["e"] + d1 + d2, 3)) for w in W[n2:]]
json.dump(out, open("words_fixed3.json", "w"), ensure_ascii=False)
print("dur", len(Y) / sr, "last", out[-1]["e"]); print(" ".join(w["t"] for w in out))
