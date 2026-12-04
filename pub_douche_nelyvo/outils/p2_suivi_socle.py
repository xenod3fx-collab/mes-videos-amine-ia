# Phase 2 : suivi du lettrage "Havie" (frame réf 58) par ECC affine enchaîné, avant/arrière
import cv2, numpy as np, json
W='/home/user/mes-videos-amine-ia/pub_douche_nelyvo/work/'
REF=58; C0=np.array([410.0,934.0])
HX,HY=90,55
_cache={}
def hp(i):
    if i not in _cache:
        g=cv2.cvtColor(cv2.imread(W+f'src_frames/f_{i:03d}.png'),cv2.COLOR_BGR2GRAY).astype(np.float32)
        _cache[i]=g-cv2.GaussianBlur(g,(0,0),5)
    return _cache[i]
def step(i_cur,i_next,M_cur):
    c=(M_cur@np.array([C0[0],C0[1],1.0]))[:2]
    x0=int(round(c[0]-HX)); y0=int(round(c[1]-HY))
    T=hp(i_cur)[y0:y0+2*HY,x0:x0+2*HX].copy(); I=hp(i_next)[y0:y0+2*HY,x0:x0+2*HX].copy()
    # init translation par corrélation de phase
    (dx,dy),_=cv2.phaseCorrelate(T,I)
    warp=np.array([[1,0,dx],[0,1,dy]],np.float32)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6)
    try: cc,warp=cv2.findTransformECC(T,I,warp,cv2.MOTION_AFFINE,crit,None,5)
    except cv2.error: cc=-1
    D=np.eye(3); D[:2,:2]=warp[:,:2]; D[:2,2]=warp[:,2]
    O=np.eye(3); O[:2,2]=[x0,y0]; Oi=np.eye(3); Oi[:2,2]=[-x0,-y0]
    G=O@D@Oi            # cur(plein cadre) -> next(plein cadre)
    return G@M_cur, cc
M={REF:np.eye(3)}; cc_log={}
for rng in (range(REF,0,-1),range(REF,60)):          # arrière puis avant
    cur=REF
    for i in rng:
        nxt=i-1 if rng.step<0 else i+1
        if nxt<1 or nxt>60 or (rng.step>0 and nxt<=REF): 
            if rng.step>0 and nxt<=REF: continue
            break
        M[nxt],cc=step(i,nxt,M[i]); cc_log[nxt]=round(float(cc),3)
json.dump({str(k):v.tolist() for k,v in M.items()},open(W+'suivi_socle.json','w'))
print('frames suivies',min(M),'->',max(M)); print('cc faibles (<0.35):',{k:v for k,v in sorted(cc_log.items()) if v<0.35})
# vérification visuelle : boîte du lettrage projetée
box=np.array([[-30,-14,1],[30,-14,1],[30,14,1],[-30,14,1]],float).T+np.array([[C0[0]],[C0[1]],[0]])
tiles=[]
for i in [20,24,28,32,36,40,44,48,52,56,58,60]:
    if i not in M: continue
    im=cv2.imread(W+f'src_frames/f_{i:03d}.png')
    pts=(M[i]@box)[:2].T.astype(np.int32)
    cv2.polylines(im,[pts],True,(0,255,0),1)
    c=pts.mean(axis=0).astype(int)
    crop=im[max(c[1]-70,0):c[1]+70,max(c[0]-110,0):c[0]+110]; crop=cv2.resize(crop,(220,140))
    cv2.putText(crop,f'f{i}',(4,14),cv2.FONT_HERSHEY_SIMPLEX,0.45,(255,255,255),1); tiles.append(crop)
while len(tiles)%4: tiles.append(np.zeros_like(tiles[0]))
sheet=np.vstack([np.hstack(tiles[k:k+4]) for k in range(0,len(tiles),4)])
cv2.imwrite('/tmp/claude-0/s/480655821558/scratchpad/suivi_check.png',cv2.resize(sheet,None,fx=1.4,fy=1.4))
