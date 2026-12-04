import sys, os, json, time
sys.path.insert(0, '/tmp/claude-0/s/807254263493/scratchpad/tools')
import build, ads

OUT = '/tmp/claude-0/s/807254263493/scratchpad/out/'
os.makedirs(OUT, exist_ok=True)

if __name__ == '__main__':
    ids = sys.argv[1].split(',')
    preview = len(sys.argv) > 2 and sys.argv[2] == 'preview'
    for i in ids:
        t0 = time.time()
        ad = ads.ADS[i]
        path = OUT + f'Nelyvo_{i}.mp4' if not preview else OUT + f'prev_{i}.mp4'
        info = build.render_ad(ad, path, preview=preview)
        print(i, 'done', round(time.time() - t0), 's', path, flush=True)
