import json,os,sys,base64,subprocess,urllib.request
sys.path.insert(0,os.path.dirname(__file__)); from scripts import SCRIPTS,spoken
S=os.path.dirname(os.path.abspath(__file__)); out=f"{S}/tts"; os.makedirs(out,exist_ok=True)
vids=sys.argv[1:] or list(SCRIPTS)
for v in vids:
  sc=SCRIPTS[v]; ch=sc['chunks']
  for i,(t,txt) in enumerate(ch):
    fn=f"{out}/{v}_{i:02d}"
    if os.path.exists(fn+'.json'): continue
    body={"text":spoken(txt),"model_id":"eleven_multilingual_v2","language_code":"fr",
      "voice_settings":{"stability":0.45,"similarity_boost":0.8,"style":0.3,"use_speaker_boost":True,"speed":1.0},
      "previous_text":spoken(ch[i-1][1]) if i else None,"next_text":spoken(ch[i+1][1]) if i+1<len(ch) else None}
    req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{sc['voice']}/with-timestamps?output_format=mp3_44100_128",
      data=json.dumps(body).encode(),headers={"Content-Type":"application/json","xi-api-key":"x"})
    d=json.load(urllib.request.urlopen(req,timeout=120))
    open(fn+'.mp3','wb').write(base64.b64decode(d['audio_base64']))
    json.dump(d['alignment'],open(fn+'.json','w'))
    print(v,i,round(d['alignment']['character_end_times_seconds'][-1],2),flush=True)
