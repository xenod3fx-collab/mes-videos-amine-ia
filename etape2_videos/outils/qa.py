import sys, json, subprocess, re, os, wave
import numpy as np
OUT = '/tmp/claude-0/s/807254263493/scratchpad/out/'
sys.path.insert(0, '/tmp/claude-0/s/807254263493/scratchpad/tools')
import ads


def probe(f):
    j = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f]))
    v = [s for s in j['streams'] if s['codec_type'] == 'video'][0]
    a = [s for s in j['streams'] if s['codec_type'] == 'audio'][0]
    return dict(w=v['width'], h=v['height'], fps=v['r_frame_rate'], vcodec=v['codec_name'], pix=v['pix_fmt'],
                acodec=a['codec_name'], ar=a['sample_rate'], ch=a['channels'], dur=float(j['format']['duration']),
                size_mb=round(int(j['format']['size']) / 1e6, 1), vdur=float(v.get('duration', 0)), adur=float(a.get('duration', 0)))


def loudness(f):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', f, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    t = r.stderr
    lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', t)[-1]
    lra = re.findall(r'LRA:\s+(-?[\d.]+) LU', t)[-1]
    tp = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', t)[-1]
    return float(lufs), float(lra), float(tp)


def tonal(f):
    tmp = '/tmp/claude-0/s/807254263493/scratchpad/tmpf/_qa.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vn', '-ac', '1', '-ar', '48000', tmp], check=True)
    w = wave.open(tmp)
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if np.abs(a).max() < 1e-4:
        return 0, 0
    N = 8192
    S = np.array([np.abs(np.fft.rfft(a[i:i + N] * np.hanning(N))) for i in range(0, len(a) - N, N // 2)])
    f_ = np.fft.rfftfreq(N, 1 / 48000)
    pers = 0
    mk = (f_ > 150) & (f_ < 4000)
    for s in S:
        fl = np.convolve(s, np.ones(41) / 41, 'same')
        if (s / (fl + 1e-9))[mk].max() > 8 and s.mean() > 1e-3:
            pers += 1
    return pers, len(S)


if __name__ == '__main__':
    rows = []
    for k in ads.ORDER:
        f = OUT + f'Nelyvo_{k}.mp4'
        if not os.path.exists(f):
            print(k, 'MISSING'); continue
        p = probe(f)
        info = json.load(open(OUT + f'Nelyvo_{k}.json'))
        lum = info['lum_every3']
        l0 = lum[0]
        mx = max(lum)
        lufs, lra, tp = loudness(f)
        pers, tot = tonal(f)
        shots = info['shots']
        long_ = [s['dur'] for s in shots[:-1] if s['dur'] > 3.0]
        rows.append(dict(id=k, **p, lum0=l0, lummax=mx, lum0_rank=sum(1 for v in lum if v > l0 + 0.5), lufs=lufs, lra=lra, tp=tp,
                         tonal=f'{pers}/{tot}', shots=len(shots), shortest=min(s['dur'] for s in shots), longest=max(s['dur'] for s in shots[:-1]),
                         long_=long_))
        r = rows[-1]
        print(f"{k}: {r['w']}x{r['h']} {r['fps']} {r['vcodec']}/{r['pix']} {r['acodec']} {r['ar']}Hz x{r['ch']} dur {r['dur']:.2f} (v {r['vdur']:.2f} a {r['adur']:.2f}) {r['size_mb']}MB | "
              f"lum0 {l0:.0f} max {mx:.0f} brighter-than-first {r['lum0_rank']}/{len(lum)} | {lufs} LUFS LRA {lra} TP {tp} | tonal {r['tonal']} | shots {r['shots']} min {r['shortest']} max {r['longest']}")
    json.dump(rows, open(OUT + 'qa_rows.json', 'w'))
