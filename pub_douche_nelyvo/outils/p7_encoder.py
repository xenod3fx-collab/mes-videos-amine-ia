import sys, subprocess, cv2, numpy as np
sys.path.insert(0,'/home/user/mes-videos-amine-ia/pub_douche_nelyvo/outils')
import p6_texte_fr as T
W='/home/user/mes-videos-amine-ia/pub_douche_nelyvo/'
N=176; FPS=24; DUR=N/FPS
# audio : bruit blanc du site (lumivia_bruit_4.mp4 "Bruit blanc"), coupé, fondus, -1,8 dB (=> ~ -23 LUFS)
subprocess.run(['ffmpeg','-v','error','-y','-i',W+'src/bruit_blanc.wav','-t',f'{DUR:.4f}','-af',
  f'volume=-1.8dB,afade=t=in:st=0:d=0.25,afade=t=out:st={DUR-0.7:.4f}:d=0.7',W+'work/audio_final.wav'],check=True)
a,sh,_=T.build(46)
out=W+'out/pub_douche_nelyvo_FR_1080x1920.mp4'
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(FPS),'-i','-','-i',W+'work/audio_final.wav',
 '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
 '-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for k in range(1,N+1):
    im=cv2.imread(W+f'work/final720/n_{k:03d}.png')
    p.stdin.write(T.apply(T.upscale(im),a,sh).tobytes())
p.stdin.close(); p.wait(); print('encodage terminé, code',p.returncode)
