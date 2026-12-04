import subprocess, json, sys, numpy as np
sys.path.insert(0,'/tmp/claude-0/s/807254263493/scratchpad/tools')
import ads
OUT='/tmp/claude-0/s/807254263493/scratchpad/out/'
W,H=135,240
for k in ads.ORDER:
    f=OUT+f'Nelyvo_{k}.mp4'
    p=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True)
    a=np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W).astype(np.float32)
    d=np.abs(np.diff(a,axis=0)).mean((1,2))
    j=json.load(open(OUT+f'Nelyvo_{k}.json'))
    cuts=[];t=0
    for s in j['shots']:
        t+=s['dur']; cuts.append(int(round(t*30)))
    cutset=set()
    for c in cuts: cutset.update({c-2,c-1,c,c+1})
    med=np.median(d)
    spikes=[(i+1,round(float(v),1)) for i,v in enumerate(d) if v>max(3*med,2.5) and (i+1) not in cutset]
    lum=a.mean((1,2))
    jumps=[(i+1,round(float(lum[i+1]-lum[i]),1)) for i in range(len(lum)-1) if abs(lum[i+1]-lum[i])>6 and (i+1) not in cutset]
    print(k,'frames',len(a),'median diff %.2f'%med,'max non-cut diff %.1f'%max([v for i,v in enumerate(d) if (i+1) not in cutset]+[0]),'| spikes',spikes[:6],'| lum jumps',jumps[:6])
