import json,os,urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=dict(
 storm=("Violent ocean storm ambience, deep roaring wind and huge swells, dark cinematic, seamless",15,.5),
 wave=("Gigantic tidal wave rising and looming, very deep sub rumble growing, water mass groaning, cinematic",6,.6),
 push=("Huge wall of water slamming against an invisible magical force shield, heavy water impact with deep energy hum",4,.6),
 snuff=("Large magical flame flickers then is suddenly snuffed out, airy whoosh out, soft hiss of smoke, then silence",3,.6),
 ignite=("Two fists burst into flames, powerful fire ignition whoosh, crackling flames, punchy cinematic",3,.6),
 charge=("Energy fireball charging up, rising intense hum with crackling fire and sparks sucked inward, building tension riser",3,.6),
 fire=("Massive fireball cannon blast launched, explosive whoosh roaring across water at high speed, doppler",4,.6),
 split=("Enormous explosion of water, ocean ripping apart, thunderous crack then colossal waterfall roar, deep sub bass boom",6,.6),
 dive=("Fast fly-through wind whoosh between two giant waterfalls, roaring water passing on both sides",4,.6),
 strain=("Heavy water pressure pushing, rumbling waterfall walls, creaking pressure, underwater groan",8,.5),
 beast=("Colossal sea monster awakening deep growl under water, extremely low guttural rumble rising into a terrifying roar",5,.6),
 eye=("Giant wet eyelid snapping open, squelch and deep cinematic horror impact boom",3,.6),
 music=("Epic dark orchestral trailer cue, pulsing low strings and taiko drums building steadily, heroic brass swell, no vocals",22,.5))
Path('sfx').mkdir(exist_ok=True)
def go(k):
    t,d,i=P[k];p=Path('sfx')/(k+'.mp3')
    if p.exists():return k,'have'
    r=urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation',data=json.dumps(dict(text=t,duration_seconds=d,prompt_influence=i)).encode(),headers={'xi-api-key':os.environ['ELEVENLABS_API_KEY'],'Content-Type':'application/json'})
    try:p.write_bytes(urllib.request.urlopen(r,timeout=120).read());return k,'ok'
    except urllib.error.HTTPError as e:return k,e.code,e.read()[:200]
with ThreadPoolExecutor(3) as x:
    for q in x.map(go,P):print(q)
