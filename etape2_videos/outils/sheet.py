import sys, subprocess, os, json
from PIL import Image, ImageDraw
def sheet(mp4, out, step=0.5, cols=8, tw=180):
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',mp4]))
    ts=[round(i*step,3) for i in range(int(d/step)+1) if i*step<d-0.01]
    ts.append(round(d-1/30,3))
    ims=[]
    for t in ts:
        p=f'/tmp/claude-0/s/807254263493/scratchpad/tmpf/_s.png'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',mp4,'-frames:v','1',p],check=True)
        im=Image.open(p).convert('RGB'); th=int(tw*16/9); im=im.resize((tw,th),Image.LANCZOS)
        ImageDraw.Draw(im).text((4,4),f'{t:.2f}',fill=(255,255,0)); ims.append(im)
    rows=(len(ims)+cols-1)//cols
    s=Image.new('RGB',(cols*(tw+4),rows*(th+4)),(10,10,10))
    for i,im in enumerate(ims): s.paste(im,((i%cols)*(tw+4),(i//cols)*(th+4)))
    s.save(out); return s.size
if __name__=='__main__':
    print(sheet(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 0.5, int(sys.argv[4]) if len(sys.argv)>4 else 8))
