import sys, json, wave, numpy as np
from faster_whisper import WhisperModel
w = wave.open(sys.argv[1]); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
if sr != 16000:
    import subprocess
x = x  # expected 16k input
m = WhisperModel("/home/user/work/wmodel/small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(x, language="es", word_timestamps=True, beam_size=5)
out = []
for s in segs:
    for wd in s.words: out.append({"t": wd.word.strip(), "s": round(wd.start, 3), "e": round(wd.end, 3)})
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
print(" ".join(f"{o['t']}[{o['s']:.2f}]" for o in out))
