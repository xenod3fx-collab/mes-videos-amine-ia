# Phase 4 : animation du dernier plan (lampe seule, sans personne) via Seedance image-vers-vidéo
import sys
sys.path.insert(0,'/home/user/mes-videos-amine-ia/pub_douche_nelyvo/outils')
import replicate_run as R
W='/home/user/mes-videos-amine-ia/pub_douche_nelyvo/work/'
tag=sys.argv[1] if len(sys.argv)>1 else 'a'
seed=int(sys.argv[2]) if len(sys.argv)>2 else 7
prompt=("Locked-off camera, vertical 9:16. A glowing amber textured-glass lamp with a dark base sits perfectly still on a bathroom vanity. "
        "Only the light moves: warm water-ripple light patterns drift slowly across the tiled wall, the round wall mirror and the plant behind, "
        "and the glow inside the lamp breathes very gently. Dim, cozy, calm atmosphere, photorealistic, same warm orange colour grade. "
        "The lamp, its glass dome and its dark base stay exactly unchanged. No people, no hands, no text or lettering anywhere, no cables, no extra objects.")
inp={'image':R.data_uri(W+'ai_source_f60.jpg','image/jpeg'),'prompt':prompt,'duration':4,'resolution':'720p','aspect_ratio':'9:16','fps':24,'camera_fixed':True,'seed':seed}
p=R.create('bytedance/seedance-1-lite',inp)
if 'id' not in p: print('CREATE ERROR',p); sys.exit(1)
print('prediction',p['id'],flush=True)
p=R.wait(p['id'],every=6,limit=900)
print('status',p['status'],p.get('metrics'),flush=True)
if p['status']!='succeeded': print('ERR',p.get('error'),str(p.get('logs'))[-600:]); sys.exit(2)
out=p['output']; out=out if isinstance(out,str) else out[0]
R.download(out,W+f'dernier_plan_{tag}.mp4'); print('saved',W+f'dernier_plan_{tag}.mp4')
