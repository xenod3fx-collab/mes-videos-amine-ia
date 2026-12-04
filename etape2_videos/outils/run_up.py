import sys, json, time, base64, urllib.request
sys.path.insert(0, '/tmp/claude-0/s/807254263493/scratchpad/tools')
import gen
from concurrent.futures import ThreadPoolExecutor
BASE = '/tmp/claude-0/s/807254263493/scratchpad/up/'
VER = open(BASE + 'esrgan_version.txt').read().strip()
def uri(p): return "data:video/mp4;base64," + base64.b64encode(open(p, 'rb').read()).decode()
jobs = [('r1c_bright', 'r1c_bright_in.mp4'), ('r1c_dim', 'r1c_dim_in.mp4'), ('r3', 'r3_in.mp4')]
def run(j):
    name, p = j
    t0 = time.time()
    try:
        for attempt in range(6):
            try:
                pred = gen._req(f"{gen.API}/predictions", {"version": VER, "input": {"video_path": uri(BASE + p), "resolution": "FHD", "model": "RealESRGAN_x4plus"}})
                break
            except urllib.error.HTTPError as e:
                msg = e.read().decode()[:300]
                if e.code == 429: time.sleep(12); continue
                raise RuntimeError(f"HTTP {e.code} {msg}")
        while pred["status"] not in ("succeeded", "failed", "canceled"):
            if time.time() - t0 > 900: raise RuntimeError("timeout")
            time.sleep(4); pred = gen._req(pred["urls"]["get"])
        if pred["status"] != "succeeded": raise RuntimeError(str(pred.get("error")))
        out = pred["output"]; url = out[0] if isinstance(out, list) else out
        rq = urllib.request.Request(url, headers={"User-Agent": gen.UA})
        with urllib.request.urlopen(rq, timeout=300) as resp, open(BASE + f"{name}_esrgan.mp4", "wb") as f: f.write(resp.read())
        return name, 'ok', round(time.time() - t0)
    except Exception as e:
        return name, 'ERR', str(e)[:300]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run, jobs): print(r, flush=True)
