import json,os,base64,urllib.request,re,subprocess as sp
import numpy as np,soundfile as sf
from pathlib import Path
L=[("Every night, the sea tries to swallow our island!",.15),("And every night... my dad held it back.",.3),("But tonight, his flame went out.",.35),("So I lit mine!",.3),("One shot. Everything I had!",.0),("The ocean ripped in two!",.0),("And there he was. Still holding on!",.0),("But Dad wasn't holding back the sea.",.0),("He was holding back... what's IN it!",.0)]
text=' '.join(l for l,_ in L)
if not Path('spoken.mp3').exists():
    r=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{os.environ['ELEVENLABS_VOICE_ID']}/with-timestamps",data=json.dumps(dict(text=text,model_id='eleven_multilingual_v2',voice_settings=dict(speed=1.03,stability=.3,similarity_boost=.8,style=.55,use_speaker_boost=True))).encode(),headers={'xi-api-key':os.environ['ELEVENLABS_API_KEY'],'Content-Type':'application/json'})
    try:res=json.load(urllib.request.urlopen(r,timeout=100))
    except urllib.error.HTTPError as e:raise SystemExit(f'{e.code} {e.read()[:300]}')
    Path('spoken.mp3').write_bytes(base64.b64decode(res['audio_base64']));Path('spoken.json').write_text(json.dumps(res['alignment']))
A=json.load(open('spoken.json'));t=''.join(A['characters']);s=A['character_start_times_seconds'];e=A['character_end_times_seconds']
p=0
for l,_ in L:
    i=t.index(l,p);p=i+len(l);print(round(s[i],2),round(e[p-1],2),round(e[p-1]-s[i],2),l)
