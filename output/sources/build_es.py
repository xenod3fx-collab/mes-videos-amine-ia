import json, os, re, subprocess, sys
S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, S)
from scripts_es import SCRIPTS, spoken, HOOKS_ES, TAGLINE, DEEP
import gfx

U = "/root/.claude/uploads/1346548d-f119-5d7e-9894-cf1b85740844"
SRC = {"v1": "decf4656-nelyvo_1.mp4", "v2": "730855ae-nelyvo_2.mp4", "v3": "47c75da6-nelyvo_3.mp4", "v4": "9565d774-neyvo_4.mp4"}
# centre Y of the old burned-in captions (to cover with new captions)
BAND = {"v1": 1002, "v2": 898, "v3": 982, "v4": 862}
INK, BL, YE = gfx.INK, (40, 120, 190), (230, 160, 0)
HOOKS = {  # (lines, show_until, centre_y, min_w, min_h)
 "v1": ([[("Et si votre chat", INK)], [("SOUFFRAIT", BL)], [("en silence ?", INK)]], 6.4, 300, 420, 0),
 "v2": ([[("Mon chat ne ", INK), ("LÂCHE PLUS", BL)], [("ce petit bâtonnet", INK)]], 3.0, 300, 0, 0),
 "v3": ([[("Pourquoi ton chat", INK)], [("MORDILLE", BL), (" tout ?", INK)]], 3.2, 300, 0, 0),
 "v4": ([[("Le secret des", INK)], [("CHATS JAPONAIS", BL)], [("pour des dents au top", INK)]], 6.5, 334, 500, 220),
}
END = 3.0
XF = 0.4
OUT = "/home/user/mes-videos-amine-ia/output"
W = f"{S}/work"; os.makedirs(W, exist_ok=True); os.makedirs(OUT, exist_ok=True)


def _hk(lines):
    out = []
    for ln in lines:
        parts = []
        for k, seg in enumerate(ln[0].split("*")):
            if seg: parts.append((seg, BL if k % 2 else INK))
        out.append(parts)
    return out
for _v, _l in HOOKS_ES.items():
    HOOKS[_v] = (_hk(_l),) + HOOKS[_v][1:]

HOOKS["v4"] = (HOOKS["v4"][0], 6.5, 300, 520, 300)

def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)


def tokens(s):
    toks = s.split()
    out = []
    for t in toks:
        if re.fullmatch(r"[\W_]+", t) and out:
            out[-1] += " " + t if t in ":?!;" else t
        else:
            out.append(t)
    return out


def chunk_words(v, i, text):
    al = json.load(open(f"{S}/tts_es/{v}_{i:02d}.json"))
    chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    # spoken words with times
    sw, cur, cs = [], "", None
    for c, a, b in zip(chars, st, en):
        if c.isspace():
            if cur: sw.append((cur, cs, pe)); cur = ""
            continue
        if not cur: cs = a
        cur += c; pe = b
    if cur: sw.append((cur, cs, pe))
    # merge pure punctuation tokens
    m = []
    for w in sw:
        if re.fullmatch(r"[\W_]+", w[0]) and m:
            m[-1] = (m[-1][0] + w[0], m[-1][1], w[2])
        else:
            m.append(w)
    disp = tokens(text)
    res, k = [], 0
    for dtok in disp:
        n = len(tokens(spoken(dtok)))
        seg = m[k:k + n]; k += n
        if not seg:
            seg = [m[-1]]
        res.append((dtok, seg[0][1], seg[-1][2]))
    assert k == len(m), (v, i, k, len(m), disp, [x[0] for x in m])
    return res, en[-1]


def layout(v):
    sc = SCRIPTS[v]; ch = sc["chunks"]
    limit = sc["cut"] + END - 0.3
    placed, prev_end, words = [], 0.0, []
    for i, c in enumerate(ch):
        t, txt = c[0], c[1]
        ws, d = chunk_words(v, i, txt)
        nxt = ch[i + 1][0] if i + 1 < len(ch) else limit
        win = nxt - t - 0.12
        tempo = 1.0
        if d > win:
            tempo = min(1.08, d / win)
        start = max(t, prev_end + 0.12)
        d2 = d / tempo
        placed.append((i, start, tempo))
        prev_end = start + d2
        for (w, a, b) in ws:
            words.append((w, start + a / tempo, start + b / tempo, i))
    print(v, "narration ends", round(prev_end, 2), "limit", round(limit, 2), "drift max", round(max(p[1] - ch[p[0]][0] for p in placed), 2))
    return placed, words


def narration(v, placed, total):
    ins, flt = [], []
    for j, (i, start, tempo) in enumerate(placed):
        ins += ["-i", f"{S}/tts_es/{v}_{i:02d}.mp3"]
        deep = len(SCRIPTS[v]["chunks"][i]) > 2
        f = f"[{j}:a]asetrate=41454,aresample=48000,atempo=1.06383," if deep else f"[{j}:a]aresample=48000,"
        if tempo != 1.0: f += f"atempo={tempo:.4f},"
        f += f"adelay={int(start*1000)}:all=1[a{j}]"
        flt.append(f)
    mix = "".join(f"[a{j}]" for j in range(len(placed))) + f"amix=inputs={len(placed)}:normalize=0,apad,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=9[out]"
    out = f"{W}/es_{v}_voice.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(flt + [mix]), "-map", "[out]", "-ac", "2", "-ar", "48000", out], check=True)
    return out


def ass_time(t):
    t = max(t, 0); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def make_ass(v, words, total):
    y = BAND[v]
    groups, cur = [], []
    for w in words:
        clean = w[0]
        cur.append(w)
        txt = " ".join(x[0].replace("*", "") for x in cur)
        nxt_len = len(txt)
        end_punct = re.search(r"[.,!?:…]$", clean.replace("*", ""))
        if len(cur) >= 3 or nxt_len >= 13 or end_punct:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    # avoid groups crossing chunks is fine; build events
    ev = []
    for gi, g in enumerate(groups):
        st = 0.0 if gi == 0 else g[0][1]
        en = groups[gi + 1][0][1] if gi + 1 < len(groups) else max(g[-1][2] + 0.3, total - 3.4)
        en = max(en, st + 0.3)
        parts = []
        for (w, a, b, ci) in g:
            key = "*" in w
            t = w.replace("*", "").upper()
            t = re.sub(r"(\.\.\.|[.,;])$", "", t)
            t = t.replace("NELYVO.COM", "NELYVO.COM")
            if key:
                parts.append("{\\c&HBE7828&}" + t + "{\\c&H302828&}")
            else:
                parts.append(t)
        line = " ".join(parts)
        anim = "{\\pos(360,%d)\\fscx78\\fscy78\\t(0,90,\\fscx110\\fscy110)\\t(90,170,\\fscx100\\fscy100)}" % y
        ev.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Cap,,0,0,0,,{anim}{line}")
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Baloo 2,68,&H00302828,&H00302828,&H00FFFAEC,&H00000000,-1,0,0,0,100,100,1,0,1,0,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    p = f"{W}/es_{v}.ass"
    open(p, "w").write(hdr + "\n".join(ev) + "\n")
    return p


def endcard_video():
    p = f"{W}/endcard_es.mp4"
    if not os.path.exists(p):
        gfx.endcard_frames(f"{W}/endcard_es", tagline=TAGLINE)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", f"{W}/endcard_es/f%03d.png", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", p], check=True)
    return p


def build(v):
    sc = SCRIPTS[v]
    cut = sc["cut"]
    total = cut + END - XF
    placed, words = layout(v)
    wav = narration(v, placed, total)
    ass = make_ass(v, words, total)
    lines, until, cy, mw, mh = HOOKS[v]
    hp = f"{W}/es_{v}_hook.png"
    hw, hh = gfx.hook_png(lines, hp, mw, mh)
    gfx.caption_bar(f"{W}/bar.png")
    ec = endcard_video()
    by = BAND[v] - 65
    fc = (
        f"[0:v]trim=0:{cut},setpts=PTS-STARTPTS,fps=24,"
        # gentle punch-in on the hook (1.2s), then normal framing
        f"scale=w='trunc(720*(1+0.07*max(0,1-t/1.2))/2)*2':h='trunc(1280*(1+0.07*max(0,1-t/1.2))/2)*2':eval=frame,crop=720:1280,setsar=1,"
        f"eq=contrast=1.03:saturation=1.06:gamma=1.0,unsharp=5:5:0.35,format=yuv420p,tpad=stop_mode=clone:stop_duration=1[c1];"
    )
    c1 = "c1"
    fc += (
        f"[2:v]format=rgba,fade=t=out:st={until-0.3}:d=0.3:alpha=1[hk];"
        f"[1:v]format=rgba[bar];[{c1}][bar]overlay=(W-w)/2:{BAND[v]}-h/2+4:shortest=0:eof_action=repeat[c1b];"
        f"[c1b][hk]overlay=(W-w)/2:{cy}-h/2+25:enable='lt(t,{until})'[c2];"
        f"[c2]ass='{ass}'[c3];"
        f"[3:v]fps=24,format=yuv420p,setsar=1[ec];"
        f"[c3][ec]xfade=transition=fade:duration={XF}:offset={cut-XF}[v]"
    )
    out = f"{OUT}/nelyvo_ES_{v}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", f"{W}/{v}_clean_raw.mp4", "-loop", "1", "-i", f"{W}/bar.png", "-loop", "1", "-i", hp, "-i", ec, "-i", wav,
           "-filter_complex", fc, "-map", "[v]", "-map", "4:a",
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "6M", "-bufsize", "12M", "-minrate", "2M",
           "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "24", "-g", "48",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart",
           "-map_metadata", "-1", "-metadata", "title=Nelyvo ES", out]
    subprocess.run(cmd, check=True)
    print("built", out, round(dur(out), 2))


if __name__ == "__main__":
    for v in sys.argv[1:] or ["v1", "v2", "v3", "v4"]:
        build(v)
