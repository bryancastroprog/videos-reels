import numpy as np, wave, sys, json
w = wave.open("clean48.wav"); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
hop = int(0.01 * sr); n = len(x) // hop
rms = np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop] ** 2) + 1e-12) for i in range(n)])
db = 20 * np.log10(rms)
TH = float(sys.argv[1]); KEEP = float(sys.argv[2]); LEAD = 0.06
voiced = db > TH
# bridge tiny blips (<60ms) inside silence
k=0
while k < len(voiced):
    if voiced[k]:
        j=k
        while j < len(voiced) and voiced[j]: j+=1
        if j-k < 6 and k>0 and j<len(voiced): voiced[k:j]=False
        k=j
    else: k+=1
# smooth: fill gaps < 0.12 s
idx = np.where(voiced)[0]
first, last = idx[0], idx[-1]
segs = []  # silent runs
i = first
while i <= last:
    if not voiced[i]:
        j = i
        while j <= last and not voiced[j]: j += 1
        segs.append((i, j)); i = j
    else: i += 1
keep = []; cur = max(0, first * hop - int(LEAD * sr)); mapping = []  # (orig_t, new_t)
out = []; newt = 0.0
def add(a, b):
    global newt
    mapping.append((a / sr, newt)); out.append(x[a:b]); newt += (b - a) / sr
pos = cur
for (a, b) in segs:
    dur = (b - a) * 0.01
    if dur > KEEP:
        cut0 = a * hop + int(KEEP / 2 * sr); cut1 = b * hop - int(KEEP / 2 * sr)
        add(pos, cut0); pos = cut1
add(pos, min(len(x), last * hop + int(0.35 * sr)))
mapping.append((min(len(x), last * hop + int(0.35 * sr)) / sr, newt))
y = np.concatenate(out)
# 5ms crossfade-free fades at joins are minimal; apply tiny fades per chunk
with wave.open("comp.wav", "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump(mapping, open("map.json", "w"))
print("orig", len(x) / sr, "new", len(y) / sr, "start", first * 0.01, "cuts", sum(1 for a, b in segs if (b - a) * 0.01 > KEEP))
