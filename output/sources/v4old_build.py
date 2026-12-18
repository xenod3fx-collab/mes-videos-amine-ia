"""Build ES v4 with continuous elderly narration (no gaps), two voices."""
import json, os, re, shutil, subprocess, sys
import numpy as np
S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, S)
import build_es as B
from scripts_es import spoken

D = f"{S}/v4old"
name = sys.argv[1]
CUT = B.SCRIPTS["v4"]["cut"]; TOTAL = CUT + B.END - B.XF
SR = 44100


def load_pcm(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)


al = json.load(open(f"{D}/{name}.json"))
chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
# spoken words (skip [tags])
sw, cur, cs, pe = [], "", None, None
for c, a, b in zip(chars, st, en):
    if c.isspace():
        if cur: sw.append((cur, cs, pe)); cur = ""
        continue
    if not cur: cs = a
    cur += c; pe = b
if cur: sw.append((cur, cs, pe))
sw = [w for w in sw if not re.fullmatch(r"\[.*\]", w[0])]
m = []
for w in sw:
    if re.fullmatch(r"[\W_]+", w[0]) and m: m[-1] = (m[-1][0] + w[0], m[-1][1], w[2])
    else: m.append(w)

# display text for this voice
disp = open(f"{D}/display_{name}.txt").read()
dt = B.tokens(disp)
words, k = [], 0
for tok in dt:
    n = len(B.tokens(spoken(tok)))
    seg = m[k:k + n]; k += n
    words.append((tok, seg[0][1], seg[-1][2]))
assert k == len(m), (k, len(m))

# tighten: rebuild audio from word spans, capping gaps
pcm = load_pcm(f"{D}/{name}.mp3")
out, newt, t = [], [], 0.0
fade = int(0.006 * SR)
for i, (tok, a, b) in enumerate(words):
    nxt = words[i + 1][1] if i + 1 < len(words) else b + 0.25
    gap = max(0.0, nxt - b)
    end_sent = re.search(r"[.?!:]\**$", tok) is not None
    keep = min(gap, 0.14 if end_sent else 0.06)
    s0 = int(max(0, a - 0.02) * SR) if i == 0 else int(a * SR)
    s1 = int((b + keep) * SR)
    piece = pcm[s0:s1].copy()
    if len(piece) > 2 * fade:
        piece[:fade] *= np.linspace(0, 1, fade); piece[-fade:] *= np.linspace(1, 0, fade)
    newt.append((tok, t + (a * SR - s0) / SR if i else t + 0.02, t + (b * SR - s0) / SR))
    out.append(piece); t += len(piece) / SR
audio = np.concatenate(out)
# second pass: shrink any remaining silence (energy-based) to 0.06s
hop = int(0.01 * SR)
nfr = len(audio) // hop
rms = np.sqrt(np.mean(audio[:nfr * hop].reshape(nfr, hop) ** 2, axis=1) + 1e-9)
db = 20 * np.log10(rms / 32768 + 1e-12)
quiet = db < -40
cuts, i = [], 0
while i < nfr:
    if quiet[i]:
        j = i
        while j < nfr and quiet[j]: j += 1
        if (j - i) * 0.01 > 0.16:
            keep_fr = 10
            s0 = (i + keep_fr // 2) * hop; s1 = (j - keep_fr // 2) * hop
            if s1 > s0: cuts.append((s0, s1))
        i = j
    else:
        i += 1
segs, prev = [], 0
for s0, s1 in cuts:
    segs.append(audio[prev:s0]); prev = s1
segs.append(audio[prev:])
removed = np.array([(c[0], c[1] - c[0]) for c in cuts]) if cuts else np.zeros((0, 2))
def remap(t):
    smp = t * SR
    r = 0
    for c0, ln in removed:
        if c0 + ln <= smp: r += ln
        elif c0 < smp: r += smp - c0
    return (smp - r) / SR
audio = np.concatenate(segs)
newt = [(w, remap(a), remap(b)) for (w, a, b) in newt]
print("silences shortened:", len(cuts), "removed", round(float(removed[:, 1].sum()) / SR if len(cuts) else 0, 1), "s")
dur = len(audio) / SR
target = TOTAL - 0.5
tempo = max(1.0, dur / target)
print(name, "tight dur", round(dur, 1), "tempo", round(tempo, 3))
raw = f"{D}/{name}_tight.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", raw],
               input=np.clip(audio, -32768, 32767).astype(np.int16).tobytes(), check=True)
words_final = [(w, a / tempo, b / tempo, 0) for (w, a, b) in newt]
# deep, grave ending on the final CTA sentence
cta_start = [w for w in words_final if "merece" in w[0]]
cta_t = max(0, (cta_start[-1][1] - 1.2)) if cta_start else 999
wav = f"{B.W}/es_v4_{name}_voice.wav"
filt = (f"atempo={tempo:.4f}," if tempo > 1.0 else "") + "aresample=48000,asplit=2[a][b];" \
       f"[b]asetrate=45120,aresample=48000,atempo=1.06383[d];" \
       f"[a][d]amix=inputs=2:normalize=0:weights='1 0',volume=1[mx]"
# simpler: pitch-down only the tail after cta_t
filt = (f"[0:a]{'atempo=%.4f,' % tempo if tempo > 1 else ''}aresample=48000,asplit=2[a][b];"
        f"[a]atrim=0:{cta_t:.3f}[h];"
        f"[b]atrim={cta_t:.3f},asetpts=PTS-STARTPTS,asetrate=45120,aresample=48000,atempo=1.06383[tl];"
        f"[h][tl]concat=n=2:v=0:a=1,apad,atrim=0:{TOTAL:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-filter_complex", filt, "-map", "[o]", "-ac", "2", "-ar", "48000", wav], check=True)
print("narration end", round(words_final[-1][2], 2), "video total", round(TOTAL, 2))

# build video with these words + wav
keep = f"{B.OUT}/nelyvo_ES_v4.mp4"
bak = f"{B.W}/es_v4_backup.mp4"
shutil.copy(keep, bak)
B.layout = lambda v: (None, words_final)
B.narration = lambda v, p, tot: wav
B.build("v4")
shutil.move(keep, f"{B.OUT}/nelyvo_ES_v4_{name}.mp4")
shutil.move(bak, keep)
print("done", f"nelyvo_ES_v4_{name}.mp4")
