import sys, json
sys.path.insert(0,'/home/user/mes-videos-amine-ia/pub_douche_nelyvo/outils')
import replicate_run as R
W='/home/user/mes-videos-amine-ia/pub_douche_nelyvo/work/'
w=int(sys.argv[1]) if len(sys.argv)>1 else -1
h=int(sys.argv[2]) if len(sys.argv)>2 else -1
tag=sys.argv[3] if len(sys.argv)>3 else 'full'
inp={'video':R.data_uri(W+'in_AB.mp4','video/mp4'),'mask':R.data_uri(W+'mask_propainter.png','image/png'),
     'fp16':True,'mask_dilation':4,'neighbor_length':10,'subvideo_length':60,'raft_iter':20,'ref_stride':10,'width':w,'height':h,'save_fps':24}
p=R.create('jd7h/propainter',inp)
if 'id' not in p: print('CREATE ERROR',p); sys.exit(1)
print('prediction',p['id'],flush=True)
p=R.wait(p['id'])
print('status',p['status'],'| temps',p.get('metrics'),flush=True)
if p['status']!='succeeded': print('ERR',p.get('error'),str(p.get('logs'))[-800:]); sys.exit(2)
out=p['output']; out=out if isinstance(out,str) else (out[0] if out else None)
print('output',out); R.download(out,W+f'AB_propainter_{tag}.mp4'); print('saved')
