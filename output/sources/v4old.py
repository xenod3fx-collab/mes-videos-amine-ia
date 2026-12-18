import json,sys,os,base64,urllib.request,re
S=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,S)
from scripts_es import SCRIPTS, spoken
VOICES={"hombre":"orF2qy9215xjwqqxqsWW","mujer":"ypIbR1aohyRSdDv25DPr"}
chunks=[c[1] for c in SCRIPTS["v4"]["chunks"]]
chunks[-1]="Tu gato se lo *merece*. *nelyvo.com*"
disp=" ".join(chunks).replace("...",",").replace(", ,",",")
ins=[("y a los gatos les *encanta*.","y a los gatos les *encanta*. Sus ramas y sus *frutos* tienen un aroma que despierta su *instinto*."),
 ("lo abrazan, lo *lamen*,","lo abrazan, lo *lamen*, y vuelven a por él una y otra *vez*."),
 ("Y la placa *sigue*.","Y la placa *sigue*, día tras *día*."),
 ("con sus pequeños *frutos*.","con sus pequeños *frutos*. Nada de *químicos*, nada de productos rociados: solo madera *natural*."),
 ("para un gato *feliz*.","para un gato *feliz*. Es muy *fácil*: un palito al día, y lo renuevas cada *semana*.")]
for a,b in ins:
    assert a in disp,a; disp=disp.replace(a,b)
if len(sys.argv)>1:
    disp=disp.replace("Tu gato se lo *merece*.","Pruébalo con tu gato, y mira su *reacción*. Porque él te lo da *todo*, cada día, y se merece lo *mejor*. Tu gato se lo *merece*.")
    if sys.argv[1]=="hombre":
        disp=disp.replace("Viene de las *montañas* de Japón,","Viene de las *montañas* de Japón, donde crece desde hace *generaciones*,")
        disp=disp.replace("Ahora, piensa en *tu* gato.","Ahora, piensa en *tu* gato. En ese compañero que te espera cada tarde en la *puerta*.")
        disp=disp.replace("Pruébalo con tu gato,","Un gesto *sencillo*, que cambia su día a *día*. Es natural, es simple, y a él le *encanta*. Pruébalo con tu gato,")
open(f"{S}/v4old/display_"+sys.argv[1]+".txt","w").write(disp)
txt=spoken(disp)
def gen(name,speed,tag):
    body={"text":(tag+" " if tag else "")+txt,"model_id":"eleven_v3","language_code":"es",
          "voice_settings":{"stability":0.5,"similarity_boost":0.8,"style":0.35,"use_speaker_boost":True,"speed":speed}}
    req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICES[name]}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(),headers={"Content-Type":"application/json","xi-api-key":"x"})
    d=json.load(urllib.request.urlopen(req,timeout=300))
    open(f"{S}/v4old/{name}.mp3","wb").write(base64.b64decode(d["audio_base64"])); json.dump(d["alignment"],open(f"{S}/v4old/{name}.json","w"))
    print(name,len(txt),"chars ->",round(d["alignment"]["character_end_times_seconds"][-1],1),"s",flush=True)
for n in sys.argv[1:]: gen(n,1.1,"[serious]")
