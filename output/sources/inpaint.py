import json, subprocess, sys, time, os, urllib.request
S = os.path.dirname(os.path.abspath(__file__)); W = f"{S}/work"
VER = "e5ea7ae04e97c96a0e14c70d8e4cb899abdf326a377c01f1c10966ccd6c6bae4"
H = ["-H", "Authorization: Bearer r8_x"]


def upload(path):
    r = subprocess.run(["curl", "-s", "-m", "600", "-X", "POST", "https://api.replicate.com/v1/files", *H,
                        "-F", f"content=@{path};type=video/mp4"], capture_output=True, text=True).stdout
    return json.loads(r)["urls"]["get"]


def api(method, url, body=None):
    args = ["curl", "-s", "-X", method, url, *H, "-H", "Content-Type: application/json"]
    if body:
        open(f"{W}/body.json","w").write(json.dumps(body)); args += ["--data-binary", f"@{W}/body.json"]
    return json.loads(subprocess.run(args, capture_output=True, text=True).stdout)


def run(v, extra=None):
    import base64
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{W}/{v}_in.mp4","-c:v","libx264","-crf","17","-preset","fast",f"{W}/{v}_up.mp4"],check=True)
    vid = upload(f"{W}/{v}_up.mp4"); msk = upload(f"{W}/{v}_mask.mp4"); print(vid, msk, flush=True)
    inp = {"video": vid, "mask": msk, "mode": "video_inpainting", "fp16": True, "save_fps": 24, "mask_dilation": 4, "subvideo_length": 80}
    inp.update(extra or {})
    p = api("POST", "https://api.replicate.com/v1/predictions", {"version": VER, "input": inp})
    pid = p.get("id"); print(v, "prediction", pid, p.get("status"), p.get("detail", ""), flush=True)
    t0 = time.time()
    while True:
        time.sleep(15)
        p = api("GET", f"https://api.replicate.com/v1/predictions/{pid}")
        if p["status"] in ("succeeded", "failed", "canceled"): break
    print(v, p["status"], round(time.time() - t0), "s", p.get("error"), p.get("metrics"), flush=True)
    if p["status"] != "succeeded":
        print((p.get("logs") or "")[-1500:]); sys.exit(1)
    outs = p["output"]; outs = outs if isinstance(outs, list) else [outs]
    print(outs)
    url = [o for o in outs if "inpaint" in o] or outs
    subprocess.run(["curl", "-sL", "-o", f"{W}/{v}_clean_raw.mp4", url[-1]], check=True)


if __name__ == "__main__":
    run(sys.argv[1])
