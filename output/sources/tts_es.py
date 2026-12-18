import json,os,sys,base64,urllib.request
S=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,S)
from scripts_es import SCRIPTS,spoken
out=f"{S}/tts_es"; os.makedirs(out,exist_ok=True)
for v in sys.argv[1:] or list(SCRIPTS):
  sc=SCRIPTS[v]
  for i,c in enumerate(sc['chunks']):
    t,txt=c[0],c[1]; voice=c[2] if len(c)>2 else sc['voice']
    fn=f"{out}/{v}_{i:02d}"
    if os.path.exists(fn+'.json'): continue
    body={"text":spoken(txt),"model_id":"eleven_v3","language_code":"es",
      "voice_settings":{"stability":0.5,"similarity_boost":0.8,"style":0.3,"use_speaker_boost":True}}
    req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
      data=json.dumps(body).encode(),headers={"Content-Type":"application/json","xi-api-key":"x"})
    d=json.load(urllib.request.urlopen(req,timeout=180))
    open(fn+'.mp3','wb').write(base64.b64decode(d['audio_base64'])); json.dump(d['alignment'],open(fn+'.json','w'))
    print(v,i,round(d['alignment']['character_end_times_seconds'][-1],2),flush=True)
