# Phase 1 (v4) : luminance = masque fin ; chrominance = masque large (halo de compression)
import cv2, numpy as np, glob, os, sys
W='/home/user/mes-videos-amine-ia/pub_douche_nelyvo/work/'
t_luma=int(sys.argv[1]) if len(sys.argv)>1 else 120
t_chro=int(sys.argv[2]) if len(sys.argv)>2 else 25
only=[int(x) for x in sys.argv[3:]]            # indices à traiter (sinon tous)
bmin=np.load(W+'bmin.npy')
y0,y1,x0,x1=500,680,100,620
def mk(thr,dil):
    m=np.zeros((1280,720),np.uint8); m[y0:y1,x0:x1]=(bmin[y0:y1,x0:x1]>=thr)
    m=m*255
    return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dil,dil)),iterations=1)
mL=mk(t_luma,3); mC=mk(t_chro,7)
cv2.imwrite(W+'mask_luma.png',mL); cv2.imwrite(W+'mask_chroma.png',mC)
print('px luma',int((mL>0).sum()),'px chroma',int((mC>0).sum()))
def clean(bgr):
    ycc=cv2.cvtColor(bgr,cv2.COLOR_BGR2YCrCb)
    Y,Cr,Cb=cv2.split(ycc)
    Y2=cv2.inpaint(Y,mL,3,cv2.INPAINT_TELEA)
    Cr2=cv2.inpaint(Cr,mC,5,cv2.INPAINT_TELEA); Cb2=cv2.inpaint(Cb,mC,5,cv2.INPAINT_TELEA)
    # lissage léger de la chroma réparée uniquement dans la zone large
    soft=cv2.GaussianBlur(mC,(0,0),2.0).astype(np.float32)/255.0
    Cr2=(cv2.GaussianBlur(Cr2,(0,0),2.0)*soft+Cr2*(1-soft)).astype(np.uint8)
    Cb2=(cv2.GaussianBlur(Cb2,(0,0),2.0)*soft+Cb2*(1-soft)).astype(np.uint8)
    return cv2.cvtColor(cv2.merge([Y2,Cr2,Cb2]),cv2.COLOR_YCrCb2BGR)
if __name__=='__main__':
    files=sorted(glob.glob(W+'src_frames/f_*.png')); n=0
    for f in files:
        i=int(os.path.basename(f)[2:5])
        if i>=114: break
        if only and i not in only: continue
        cv2.imwrite(W+f'clean_frames/c_{i:03d}.png',clean(cv2.imread(f))); n+=1
    print('images nettoyées',n)
