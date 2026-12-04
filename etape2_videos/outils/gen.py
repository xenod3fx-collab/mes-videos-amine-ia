"""Replicate image generation helper.

usage (as module): from gen import generate, build_prompt, data_uri
The Replicate credential is injected by the sandbox proxy, so no Authorization header is sent here.
"""
import base64, json, os, time, urllib.request, urllib.error

UA = "curl/8.5.0"  # Cloudflare rejects the default Python user-agent
API = "https://api.replicate.com/v1"

STYLE = ("STYLE: Photorealistic vertical 9:16 photo, shot on a recent iPhone, evening, cosy French apartment, "
         "room lit only by the lamp, warm amber water-ripple light on walls and ceiling, soft deep shadows, "
         "natural grain, not a studio shot. The lamp is exactly the one in the reference image: same shape, "
         "proportions, base and colours. Keep the lamp in the middle band of the frame.")

NEGATIVE = ("NEGATIVE: no nudity, no bare torso, back or legs, no lingerie, no faces, no shower, no bathtub, "
            "no running water, no power cable, no hair dryer or electrical appliance, no text, no logo, "
            "no watermark, no deformed lamp, no extra buttons, no extra fingers.")

# technical preamble: tells an image-editing model how to use the reference photo (not part of the user's blocks)
PREAMBLE = ("The reference image shows the product: a lamp with a smooth milky frosted dome on a plain wood-grain base, "
            "no engraved text, no buttons. Reproduce this exact lamp. Create a NEW photograph of the scene below; "
            "do not copy the reference photo's hand, arm or background unless the scene asks for a hand.")


def data_uri(path):
    ext = os.path.splitext(path)[1].lower().strip(".")
    mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png"}[ext]
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def build_prompt(scene, extra=""):
    parts = [PREAMBLE, "SCENE: " + scene]
    if extra:
        parts.append(extra)
    parts += [STYLE, NEGATIVE]
    return "\n".join(parts)


def _req(url, body=None, method=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method or ("POST" if data else "GET"),
                               headers={"User-Agent": UA, "Content-Type": "application/json",
                                        "Prefer": "wait=60"})
    with urllib.request.urlopen(r, timeout=120) as resp:
        return json.loads(resp.read())


def generate(model, inputs, out_path, tries=6):
    """Run a prediction, wait for it, download the first output to out_path. Returns the prediction dict."""
    for attempt in range(tries):
        try:
            pred = _req(f"{API}/models/{model}/predictions", {"input": inputs})
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code == 429:
                wait = 12
                try:
                    wait = int(json.loads(msg).get("retry_after", 12)) + 1
                except Exception:
                    pass
                time.sleep(wait)
                continue
            raise RuntimeError(f"HTTP {e.code} {msg}")
    else:
        raise RuntimeError("rate-limited too many times")
    t0 = time.time()
    while pred["status"] not in ("succeeded", "failed", "canceled"):
        if time.time() - t0 > 600:
            raise RuntimeError("timeout")
        time.sleep(3)
        pred = _req(pred["urls"]["get"])
    if pred["status"] != "succeeded":
        raise RuntimeError(f"{pred['status']}: {pred.get('error')}")
    out = pred["output"]
    url = out[0] if isinstance(out, list) else out
    r = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(r, timeout=120) as resp, open(out_path, "wb") as f:
        f.write(resp.read())
    return pred
