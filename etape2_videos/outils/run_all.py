import sys, os, time, traceback
sys.path.insert(0, '/tmp/claude-0/s/807254263493/scratchpad/tools')
from multiprocessing import Pool
import build, ads
OUT = '/tmp/claude-0/s/807254263493/scratchpad/out/'
def job(i):
    t0 = time.time()
    try:
        build.render_ad(ads.ADS[i], OUT + f'Nelyvo_{i}.mp4')
        return i, 'ok', round(time.time() - t0)
    except Exception as e:
        return i, 'ERR ' + traceback.format_exc()[-600:], round(time.time() - t0)
if __name__ == '__main__':
    ids = sys.argv[1].split(',') if len(sys.argv) > 1 else ads.ORDER
    ids = sorted(ids, key=lambda k: -ads.ADS[k]['dur'])
    with Pool(4) as p:
        for r in p.imap_unordered(job, ids):
            print(r, flush=True)
