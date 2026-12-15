"""Original ambient instrumental for Reel 10 (synthesized, royalty-free by construction).
usage: music.py OUT.wav DUR"""
import sys, numpy as np, wave
SR = 48000
out, DUR = sys.argv[1], float(sys.argv[2])
N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
BPM = 80; BEAT = 60 / BPM; BAR = 4 * BEAT
# progression (midi): Dmaj9, Bm9, Gmaj7(#11 colour), A6sus
CH = [[50, 57, 61, 64, 66], [47, 54, 57, 61, 62], [43, 50, 54, 57, 61], [45, 52, 54, 57, 59]]
L = np.zeros(N); R = np.zeros(N)

def env(n, a, r):
    e = np.ones(n); na = min(n, int(a * SR)); nr = min(n, int(r * SR))
    e[:na] = np.linspace(0, 1, na) ** 2
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e

# 1) warm pad: detuned soft saws filtered -> approximated by few harmonics
for bi in range(int(DUR / BAR) + 2):
    st = bi * BAR - 0.6; ch = CH[bi % 4]
    s0 = max(0, int(st * SR)); s1 = min(N, int((st + BAR + 1.6) * SR))
    if s1 <= s0: continue
    tt = t[s0:s1] - st; e = env(s1 - s0, 1.2, 1.4)
    for j, m in enumerate(ch[1:]):
        f = hz(m + 12 * (j > 2) * 0)
        for det, pan in ((-0.12, 0.3), (0.12, 0.7)):
            ff = f * 2 ** (det / 12 / 4)
            w = sum(np.sin(2 * np.pi * ff * k * tt + j) / k ** 1.8 for k in range(1, 5))
            v = 0.032 * w * e * (1 + 0.15 * np.sin(2 * np.pi * 0.2 * tt + j))
            L[s0:s1] += v * (1 - pan); R[s0:s1] += v * pan
    # sub bass root
    fb = hz(ch[0] - 12)
    vb = 0.07 * np.sin(2 * np.pi * fb * tt) * env(s1 - s0, 0.6, 1.2)
    L[s0:s1] += vb; R[s0:s1] += vb

# 2) piano-like arpeggio (enters after the opening question, builds later)
def piano(f, dur, vel):
    n = int(dur * SR); tt = np.arange(n) / SR
    y = sum((0.6 ** k) * np.sin(2 * np.pi * f * (k + 1) * tt * (1 + 0.0004 * k * k)) * np.exp(-tt * (1.6 + 1.3 * k)) for k in range(6))
    y *= np.minimum(1, tt / 0.004)
    return vel * y
ARP = [1, 2, 3, 4, 3, 2, 4, 2]
for bi in range(int(DUR / BAR) + 1):
    ch = CH[bi % 4]
    for s in range(8):
        tt0 = bi * BAR + s * BEAT / 2
        if tt0 < 5.6 or tt0 > DUR - 3.0: continue
        dens = 0.5 if tt0 < 12 else 1.0
        if dens < 1 and s % 2: continue
        m = ch[ARP[s]] + 12
        vel = 0.06 * (0.8 + 0.2 * rng.random()) * (1.15 if s == 0 else 1)
        y = piano(hz(m), 2.6, vel)
        a = int(tt0 * SR); b = min(N, a + len(y)); pan = 0.35 + 0.3 * ((s * 37) % 7) / 6
        L[a:b] += y[:b - a] * (1 - pan) * 1.4; R[a:b] += y[:b - a] * pan * 1.4

# 3) soft high shimmer bell on each bar from mid-piece (visionary lift)
for bi in range(int(DUR / BAR) + 1):
    tt0 = bi * BAR
    if tt0 < 22 or tt0 > DUR - 3: continue
    y = piano(hz(CH[bi % 4][4] + 24), 3.0, 0.018)
    a = int(tt0 * SR); b = min(N, a + len(y)); L[a:b] += y[:b - a] * 0.6; R[a:b] += y[:b - a]

# 4) reverb: stereo convolution with decaying noise IR
def reverb(x, seed):
    ir_n = int(2.4 * SR); ir = np.random.default_rng(seed).standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 2.6)
    ir[:int(0.02 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
    M = 1 << int(np.ceil(np.log2(len(x) + ir_n)))
    return np.fft.irfft(np.fft.rfft(x, M) * np.fft.rfft(ir, M), M)[:len(x)]
L2 = 0.72 * L + 0.45 * reverb(L, 1); R2 = 0.72 * R + 0.45 * reverb(R, 2)
fade = np.ones(N); fi = int(1.5 * SR); fo = int(3.0 * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo) ** 1.5
st = np.stack([L2 * fade, R2 * fade], 1); st /= np.abs(st).max() / 0.89
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok", out)
