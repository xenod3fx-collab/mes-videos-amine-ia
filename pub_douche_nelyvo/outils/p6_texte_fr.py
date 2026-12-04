# Calque du texte français (1080x1920), police Playfair Display Regular, 3 lignes centrées, ombre douce
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT='/tmp/claude-0/s/480655821558/scratchpad/npmfont/package/400Regular/PlayfairDisplay_400Regular.ttf'
LINES=["J’aimerais que tout le monde sache","que se doucher sous une lumière tamisée","remet ton système nerveux à zéro"]
CY=[838.5,890.0,945.0]         # centres des 3 lignes (original 720 px x1,5)
def build(size=46,ss=2,W=1080,H=1920):
    f=ImageFont.truetype(FONT,size*ss)
    lay=Image.new('L',(W*ss,H*ss),0); d=ImageDraw.Draw(lay)
    widths=[]
    for t,cy in zip(LINES,CY):
        w=d.textlength(t,font=f); widths.append(w/ss)
        d.text((W*ss/2,cy*ss),t,font=f,fill=255,anchor='mm')
    a=np.asarray(lay.resize((W,H),Image.LANCZOS),np.float32)/255.0
    sh=np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)),np.float32)/255.0
    sh=np.roll(sh,2,axis=0)*0.45
    return a,sh,widths
def apply(img,a,sh):
    f=img.astype(np.float32)
    f=f*(1-sh[:,:,None])                       # ombre sombre
    f=f*(1-a[:,:,None])+255.0*a[:,:,None]      # texte blanc
    return np.clip(f,0,255).astype(np.uint8)
def upscale(img720):
    big=cv2.resize(img720,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    bl=cv2.GaussianBlur(big,(0,0),1.2)
    return np.clip(big.astype(np.float32)+0.35*(big.astype(np.float32)-bl.astype(np.float32)),0,255).astype(np.uint8)
