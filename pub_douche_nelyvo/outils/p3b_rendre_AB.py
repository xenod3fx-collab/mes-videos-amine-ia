import sys; sys.path.insert(0,'/home/user/mes-videos-amine-ia/pub_douche_nelyvo/outils')
import cv2, numpy as np, p3_logo as L
W='/home/user/mes-videos-amine-ia/pub_douche_nelyvo/work/'
import os; os.makedirs(W+'ab_logo',exist_ok=True)
COL=(60,105,190)
rng=np.random.default_rng(3)
def smooth_dark(img):
    # images 1-13 : lettrage d'origine à peine plus clair que le socle -> lissage local des zones sombres (convolution normalisée)
    R=cv2.GaussianBlur(img[:,:,2].astype(np.float32),(0,0),1.0)
    m=(R<78).astype(np.float32); m[:640]=0; m[1120:]=0; m=cv2.erode(m,np.ones((3,3),np.uint8))
    num=cv2.GaussianBlur(img.astype(np.float32)*m[:,:,None],(0,0),5.0); den=cv2.GaussianBlur(m,(0,0),5.0)[:,:,None]
    sm=num/np.maximum(den,1e-3); w=cv2.GaussianBlur(m,(0,0),1.2)[:,:,None]
    grain=rng.normal(0,1.6,img.shape[:2]).astype(np.float32)[:,:,None]*np.array([0.6,0.8,1.0],np.float32)[None,None,:]
    return np.clip(img.astype(np.float32)*(1-w)+(sm+grain)*w,0,255).astype(np.uint8)
# luminosité de référence (anneau autour du lettrage) pour suivre le papillotement de la lampe
ring_ref=cv2.dilate(L._mref,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,25)))-L._mref
def ring_mean(img,k):
    m=cv2.warpAffine(ring_ref,L.M[k][:2],(720,1280),flags=cv2.INTER_LINEAR)>100
    return float(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)[m].mean()) if m.sum()>50 else None
ref_mean=ring_mean(cv2.imread(W+'clean_pp/c_058.png'),58)
def center(k): return (L.M[k]@np.array([L.C0[0],L.C0[1],1.0]))[:2]
for k in range(1,114):
    img=cv2.imread(W+f'clean_pp/c_{k:03d}.png')
    if k<14: img=smooth_dark(img)
    if 14<=k<=60:
        img=L.erase_havie(img,k)
        r=ring_mean(img,k); r=1.0 if r is None else float(np.clip(r/ref_mean,0.6,1.6))
        sp=np.linalg.norm(center(min(k+1,60))-center(max(k-1,14)))/2.0
        blur=float(min(0.8+0.12*sp,3.0))
        ramp=min(1.0,(k-13)/4.0)
        col=tuple(float(np.clip(c*r,0,255)) for c in COL)
        img=L.overlay_logo(img,k,color_bgr=col,opacity=0.85,blur=blur,ramp=ramp)
    cv2.imwrite(W+f'ab_logo/a_{k:03d}.png',img)
print('rendu A+B terminé')
tiles=[]
for k in [14,18,24,30,36,42,48,52,56,60]:
    t=cv2.imread(W+f'ab_logo/a_{k:03d}.png'); c=(L.M[k]@np.array([L.C0[0],L.C0[1],1.0]))[:2].astype(int)
    cx=int(np.clip(c[0],120,600)); cy=int(np.clip(c[1],80,1200))
    t=cv2.resize(t[cy-80:cy+80,cx-120:cx+120],(240,160)); cv2.putText(t,f'f{k}',(4,14),cv2.FONT_HERSHEY_SIMPLEX,0.45,(255,255,255),1); tiles.append(t)
tiles+= [np.zeros_like(tiles[0])]*2
sheet=np.vstack([np.hstack(tiles[i:i+4]) for i in (0,4,8)])
cv2.imwrite('/tmp/claude-0/s/480655821558/scratchpad/logo_seq.png',cv2.resize(sheet,None,fx=1.4,fy=1.4))
