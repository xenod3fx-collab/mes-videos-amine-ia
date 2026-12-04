# Phase 3 : effacer "Havie" (masque de réf. suivi par M_k) + poser le logo Nelyvo suivi
import cv2, numpy as np, json
W='/home/user/mes-videos-amine-ia/pub_douche_nelyvo/work/'
M={int(k):np.array(v) for k,v in json.load(open(W+'suivi_socle.json')).items()}
C0=np.array([410.0,934.0])
_mref=cv2.imread(W+'havie_mask_ref.png',0)
_mref=cv2.dilate(_mref,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,7)))          # couvre tout le lettrage
def erase_havie(img,k):
    m=cv2.warpAffine(_mref,M[k][:2],(720,1280),flags=cv2.INTER_LINEAR)
    m=cv2.dilate((m>60).astype(np.uint8)*255,np.ones((3,3),np.uint8))
    return cv2.inpaint(img,m,4,cv2.INPAINT_TELEA)
_logo=cv2.imread('/home/user/mes-videos-amine-ia/pub_douche_nelyvo/src/logo_t.png',cv2.IMREAD_UNCHANGED)
_a=_logo[:,:,3]; ys,xs=np.where(_a>8); _a=_a[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32)/255.0
def logo_matrix(k,width=70.0,dy=1.0,scale=2.0):
    """alpha du logo (supersamplé x2) -> matrice vers le cadre k"""
    h,w=_a.shape; s=width/w
    A=np.array([[s/scale,0,C0[0]-width/2],[0,s/scale,C0[1]-(h*s)/2+dy],[0,0,1]])
    return (M[k]@A)[:2]
def overlay_logo(img,k,color_bgr=(50,95,175),opacity=0.85,blur=0.8,width=62.0,ramp=None):
    h,w=_a.shape; s=width/w; scale=2.0
    big=cv2.resize(_a,(int(round(w*s*scale)),int(round(h*s*scale))),interpolation=cv2.INTER_AREA)
    A=np.array([[1/scale,0,C0[0]-width/2],[0,1/scale,C0[1]-(h*s)/2+1.0],[0,0,1]])
    T=(M[k]@A)[:2]
    al=cv2.warpAffine(big,T,(720,1280),flags=cv2.INTER_LINEAR,borderValue=0)
    if blur>0: al=cv2.GaussianBlur(al,(0,0),blur)
    # occlusion : le logo n'existe que sur le socle sombre ; la main (nettement plus claire) passe devant
    R=cv2.GaussianBlur(img[:,:,2].astype(np.float32),(0,0),1.2)
    gate=1.0-np.clip((R-80.0)/28.0,0,1)
    al=al*gate
    o=opacity*(1.0 if ramp is None else ramp)
    al=(al*o)[:,:,None]
    col=np.array(color_bgr,np.float32)[None,None,:]
    return np.clip(img.astype(np.float32)*(1-al)+col*al,0,255).astype(np.uint8)
