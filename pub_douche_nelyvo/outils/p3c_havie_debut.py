# Images 1-13 : retrouver "Havie" par template matching (échelle+rotation) sur la référence f58, puis effacer
import cv2, numpy as np, json, sys
W='/home/user/mes-videos-amine-ia/pub_douche_nelyvo/work/'
ref=cv2.imread(W+'src_frames/f_058.png'); mref=cv2.imread(W+'havie_mask_ref.png',0)
x0,y0,x1,y1=372,912,448,956
def prep(g):
    g=cv2.GaussianBlur(g.astype(np.float32),(0,0),1.2); return g-cv2.GaussianBlur(g,(0,0),5)
gref=prep(cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY))
tpl=gref[y0:y1,x0:x1]; tmask=mref[y0:y1,x0:x1]
res={}
for k in range(1,14):
    g=prep(cv2.cvtColor(cv2.imread(W+f'src_frames/f_{k:03d}.png'),cv2.COLOR_BGR2GRAY))
    best=(-1,None)
    for s in (0.7,0.85,1.0,1.2,1.4,1.7):
        for rot in range(-40,41,10):
            Mrot=cv2.getRotationMatrix2D((tpl.shape[1]/2,tpl.shape[0]/2),rot,s)
            h,w=int(tpl.shape[0]*s*1.8)+4,int(tpl.shape[1]*s*1.8)+4
            Mrot[0,2]+=(w-tpl.shape[1])/2; Mrot[1,2]+=(h-tpl.shape[0])/2
            t=cv2.warpAffine(tpl,Mrot,(w,h)); 
            if t.std()<1e-3 or h>=g.shape[0] or w>=g.shape[1]: continue
            r=cv2.matchTemplate(g[500:1280,:],t,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
            if mx>best[0]: best=(mx,(s,rot,loc[0],loc[1]+500,w,h,Mrot.copy()))
    sc,(s,rot,lx,ly,w,h,Mrot)=best
    # matrice réf(plein cadre) -> frame k : translation(-x0,-y0) puis Mrot puis translation(lx,ly)
    A=np.eye(3); A[:2,2]=[-x0,-y0]
    R=np.eye(3); R[:2,:]=Mrot
    Tm=np.eye(3); Tm[:2,2]=[lx,ly]
    res[k]={'score':float(sc),'s':s,'rot':rot,'M':(Tm@R@A).tolist()}
    print(f'f{k}: NCC={sc:.2f} échelle={s} rot={rot} pos=({lx},{ly})')
json.dump({str(k):v for k,v in res.items()},open(W+'havie_debut.json','w'))
tiles=[]
for k in range(1,14):
    im=cv2.imread(W+f'src_frames/f_{k:03d}.png'); Mk=np.array(res[k]['M'])
    m=cv2.warpAffine(mref,Mk[:2],(720,1280),flags=cv2.INTER_LINEAR)
    cnt,_=cv2.findContours((m>60).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    br=cv2.convertScaleAbs(im,alpha=2.0); cv2.drawContours(br,cnt,-1,(0,255,0),1)
    ys,xs=np.where(m>60); cx,cy=(int(xs.mean()),int(ys.mean())) if len(xs) else (360,900)
    cx=int(np.clip(cx,100,620)); cy=int(np.clip(cy,70,1210))
    t=cv2.resize(br[cy-60:cy+60,cx-100:cx+100],(300,180),interpolation=cv2.INTER_CUBIC); cv2.putText(t,f'f{k} {res[k]["score"]:.2f}',(4,14),cv2.FONT_HERSHEY_SIMPLEX,0.45,(255,255,255),1); tiles.append(t)
tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite('/tmp/claude-0/s/480655821558/scratchpad/havie_debut.png',np.vstack([np.hstack(tiles[i:i+4]) for i in range(0,16,4)]))
