import sys, time, json, subprocess
sys.path.insert(0,'.')
from inpaint import upload, api, W
v=sys.argv[1]; extra=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
vid=upload(f"{W}/{v}_up.mp4"); print(vid,flush=True)
inp={"video":vid,"method":"hybrid","resolution":"original" ,"margin":8,"detection_interval":2,"conf_threshold":0.2}; inp.update(extra)
p=api("POST","https://api.replicate.com/v1/predictions",{"version":"247c8385f3c6c322110a6787bd2d257acc3a3d60b9ed7da1726a628f72a42c4d","input":inp})
assert p.get("id"),p
pid=p.get("id"); print(pid,p.get("status"),p.get("detail"),flush=True); t0=time.time()
while p.get("status") not in ("succeeded","failed","canceled"):
  time.sleep(15); p=api("GET",f"https://api.replicate.com/v1/predictions/{pid}")
print(p["status"],round(time.time()-t0),p.get("error"),p.get("metrics"))
if p["status"]!="succeeded": print((p.get("logs") or "")[-1200:]); sys.exit(1)
o=p["output"]; o=o[-1] if isinstance(o,list) else o
subprocess.run(["curl","-sL","-o",f"{W}/{v}_clean_raw.mp4",o],check=True)
