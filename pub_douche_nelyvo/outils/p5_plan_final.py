# Phase 5 : plan final = clip IA (63 images) ramené en 720x1280, suivi du socle (ECC), logo Nelyvo, puis assemblage 176 images
import sys; sys.path.insert(0,'/home/user/mes-videos-amine-ia/pub_douche_nelyvo/outils')
import cv2, numpy as np, os, p3_logo as L
W='/home/user/mes-videos-amine-ia/pub_douche_nelyvo/work/'
AI=W+'ai_a/v_%03d.png'; N=63
for d in ('ai_720','final720'): os.makedirs(W+d,exist_ok=True)
fr={}
for j in range(1,N+1):
    im=cv2.imread(AI%j); fr[j]=cv2.resize(im,(720,1280),interpolation=cv2.INTER_AREA); cv2.imwrite(W+f'ai_720/v_{j:03d}.png',fr[j])
def hp(j):
    g=cv2.cvtColor(fr[j],cv2.COLOR_BGR2GRAY).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),1.0); return g-cv2.GaussianBlur(g,(0,0),5)
C0=L.C0; HX,HY=90,55
Mj={1:L.M[60].copy()}
for j in range(1,N):
    c=(Mj[j]@np.array([C0[0],C0[1],1.0]))[:2]; x0=int(round(c[0]-HX)); y0=int(round(c[1]-HY))
    T=hp(j)[y0:y0+2*HY,x0:x0+2*HX].copy(); I=hp(j+1)[y0:y0+2*HY,x0:x0+2*HX].copy()
    w=np.eye(2,3,dtype=np.float32)
    try: cc,w=cv2.findTransformECC(T,I,w,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),None,5)
    except cv2.error: cc=-1; w=np.eye(2,3,dtype=np.float32)
    D=np.eye(3); D[:2,:2]=w[:,:2]; D[:2,2]=w[:,2]; O=np.eye(3); O[:2,2]=[x0,y0]; Oi=np.eye(3); Oi[:2,2]=[-x0,-y0]
    Mj[j+1]=O@D@Oi@Mj[j]
    if cc<0.5: print('cc faible',j+1,round(float(cc),2))
drift=[np.linalg.norm((Mj[j]@np.array([C0[0],C0[1],1.0]))[:2]-(Mj[1]@np.array([C0[0],C0[1],1.0]))[:2]) for j in (16,32,48,63)]
print('dérive du socle (px) à v16,v32,v48,v63 :',[round(float(d),2) for d in drift])
for j in range(1,N+1): L.M[1000+j]=Mj[j]
ring_ref=cv2.dilate(L._mref,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,25)))-L._mref
def ring_mean(img,k):
    m=cv2.warpAffine(ring_ref,L.M[k][:2],(720,1280),flags=cv2.INTER_LINEAR)>100
    return float(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)[m].mean())
m1=ring_mean(fr[1],1001); COL=(60,105,190)
for j in range(1,N+1):
    r=float(np.clip(ring_mean(fr[j],1000+j)/m1,0.6,1.6)); col=tuple(float(np.clip(c*r,0,255)) for c in COL)
    img=L.overlay_logo(fr[j],1000+j,color_bgr=col,opacity=0.85,blur=0.8)
    cv2.imwrite(W+f'final720/n_{113+j:03d}.png',img)          # fichiers 114..176
for k in range(1,114): cv2.imwrite(W+f'final720/n_{k:03d}.png',cv2.imread(W+f'ab_logo/a_{k:03d}.png'))
print('images assemblées :',len(os.listdir(W+'final720')))
