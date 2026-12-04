import cv2, numpy as np, sys
W='/home/user/mes-videos-amine-ia/pub_douche_nelyvo/work/'
bmin=np.load(W+'bmin.npy').astype(np.float32)
y0,y1,x0,x1=500,680,100,620
a=np.zeros((1280,720),np.float32)
r=bmin[y0:y1,x0:x1]; a[y0:y1,x0:x1]=np.where(r<10,0,r/255.0)
core=cv2.dilate((a>=0.65).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))*255
def unmix(p,s,core_thr_scale=1.0):
    A=(np.clip(a*s,0,0.97))[:,:,None]
    res=np.clip((p-255.0*A)/(1-A),0,255).astype(np.uint8)
    return cv2.inpaint(res,core,3,cv2.INPAINT_TELEA)
rows=[]
for i in [30,80,105]:
    p=cv2.imread(W+f'src_frames/f_{i:03d}.png').astype(np.float32)
    crops=[cv2.imread(W+f'src_frames/f_{i:03d}.png')[535:650,170:550]]
    for s in [0.5,0.65,0.8]:
        crops.append(unmix(p,s)[535:650,170:550])
    rows.append(np.hstack(crops))
sheet=np.vstack(rows)
cv2.imwrite('/tmp/claude-0/s/480655821558/scratchpad/unmix_grid.png',cv2.resize(sheet,None,fx=1.0,fy=1.0))
print(sheet.shape)
