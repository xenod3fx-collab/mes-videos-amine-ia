import sys, json, time, base64, urllib.request
sys.path.insert(0, '/tmp/claude-0/s/807254263493/scratchpad/tools')
import gen
from concurrent.futures import ThreadPoolExecutor
V = '/home/user/mes-videos-amine-ia/etape1_visuels/visuels/'
O = '/tmp/claude-0/s/807254263493/scratchpad/up/'
r = urllib.request.Request("https://api.replicate.com/v1/models/nightmareai/real-esrgan", headers={"User-Agent": gen.UA})
VER = json.loads(urllib.request.urlopen(r, timeout=30).read())['latest_version']['id']
jobs = [('G1', 'G1_main_homme.jpg'), ('G2', 'G2_main_femme.jpg'), ('G10', 'G10_telephone_ecran_noir.jpg'), ('G12', 'G12_carton_final_fond.jpg')]
def run(j):
    name, f = j
    t0 = time.time()
    try:
        for attempt in range(6):
            try:
                pred = gen._req(f"{gen.API}/predictions", {"version": VER, "input": {"image": gen.data_uri(V + f), "scale": 2, "face_enhance": False}})
                break
            except urllib.error.HTTPError as e:
                msg = e.read().decode()[:300]
                if e.code == 429: time.sleep(12); continue
                raise RuntimeError(f"HTTP {e.code} {msg}")
        while pred["status"] not in ("succeeded", "failed", "canceled"):
            if time.time() - t0 > 600: raise RuntimeError("timeout")
            time.sleep(3); pred = gen._req(pred["urls"]["get"])
        if pred["status"] != "succeeded": raise RuntimeError(str(pred.get("error")))
        out = pred["output"]; url = out[0] if isinstance(out, list) else out
        rq = urllib.request.Request(url, headers={"User-Agent": gen.UA})
        with urllib.request.urlopen(rq, timeout=300) as resp, open(O + f"{name}_up2.png", "wb") as fh: fh.write(resp.read())
        return name, 'ok', round(time.time() - t0)
    except Exception as e:
        return name, 'ERR', str(e)[:300]
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(run, jobs): print(r, flush=True)
