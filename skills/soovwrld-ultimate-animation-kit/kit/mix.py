import json,re,subprocess as sp,numpy as np,soundfile as sf,pyloudnorm as pyln
from scipy.signal import butter,sosfilt
from scipy.ndimage import uniform_filter1d
R=48000;N=R*30;M=pyln.Meter(R)
def load(p,ch=2):return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(R),'-f','f32le','-']),dtype='f').reshape(-1,ch).copy()
A=json.load(open('spoken.json'));txt=''.join(A['characters']);cs=A['character_start_times_seconds'];ce=A['character_end_times_seconds'];src=load('spoken.mp3',1)[:,0]
lines=re.findall(r'(?:.+?[!.](?:\.\.)?)(?= [A-Z]|$)',txt)
LN=["Every night, the sea tries to swallow our island!","And every night... my dad held it back.","But tonight, his flame went out.","So I lit mine!","One shot. Everything I had!","The ocean ripped in two!","And there he was. Still holding on!","But Dad wasn't holding back the sea.","He was holding back... what's IN it!"]
ST=[.22,3.35,6.2,9.45,11.05,16.35,20.45,22.95,24.72]
idx=[txt.index(l) for l in LN]
def quiet(a,b):
    # Cut between lines at the quietest 5 ms.
    x=src[int(a*R):max(int(a*R)+481,int(b*R))];w=240;q=(x[:len(x)//w*w].reshape(-1,w)**2).mean(1);return a+(q.argmin()+.5)*w/R
cut=[0]+[quiet(ce[i-2]-.03,cs[i]+.02) for i in idx[1:]]+[len(src)/R]
voice=np.zeros(N);words=[]
for k,l in enumerate(LN):
    a=src[int(cut[k]*R):int(cut[k+1]*R)].copy();n=240;a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n)
    s=int((ST[k]-(cs[idx[k]]-cut[k]))*R);s=max(0,s);voice[s:s+len(a)]+=a[:N-s]
    for m in re.finditer(r'\S+',l):
        i=idx[k]+m.start();words.append([round(s/R+cs[i]-cut[k],3),round(s/R+ce[idx[k]+m.end()-1]-cut[k],3),m.group(),k])
json.dump(words,open('words2.json','w'))
def norm(x,t):return x*10**((t-M.integrated_loudness(x))/20)
voice=norm(voice,-14.5)
fx=np.zeros((N,2))
def put(k,at,db,start=0.,dur=None,fin=.02,fout=.4):
    x=load(f'sfx/{k}.mp3')[int(start*R):];
    if dur:x=x[:int(dur*R)]
    x=x/(np.sqrt((x**2).mean())+1e-9)*10**(db/20);a=min(len(x),int(fin*R));b=min(len(x),int(fout*R));x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None]
    s=int(at*R);x=x[:max(0,N-s)];fx[s:s+len(x)]+=x
f=lambda n:(n-1)/24
put('storm',0,-33,0,14.2,.05,.8);put('wave',0,-26,0,3.2,.02,.3);put('push',3.2,-27);put('push',4.25,-29,0,1.6)
put('snuff',f(140)+.0,-27);put('ignite',f(212)+.48,-22);put('charge',f(255),-25,0,2.45,.1,.05)
put('fire',f(255)+2.4,-20);put('split',f(358),-17,0,5,.004,1.2);put('dive',f(422),-24,0,3,.2,.5);put('strain',f(480)-.2,-29,0,7,.3,1.);put('push',f(480)+1.1,-29,0,1.6)
put('beast',f(590)+.5,-25,0,4.6,.4,.3);put('eye',f(590)+1.88,-17);
t=np.arange(int(1.6*R))/R
for at,v in((f(358),.42),(f(590)+1.93,.34),(f(687),.30),(f(255)+2.42,.22)):
    b=np.sin(2*np.pi*(34*t+26*(1-np.exp(-t*9))/9*4))*np.exp(-t*3.2)*v;s=int(at*R);b=b[:N-s];fx[s:s+len(b)]+=b[:,None]
x=load('sfx/music.mp3');mu=np.zeros((N,2));L=x[:int(14.7*R)].copy();mu[:len(L)]+=L
y=x[int(7*R):int(7*R)+N-int(f(480)*R)+R].copy();y[:R]*=np.linspace(0,1,R)[:,None];s=int(f(480)*R)-R//2;y=y[:N-s];mu[s:s+len(y)]+=y
now=np.arange(N)/R;mu=norm(mu,-25)*np.interp(now,[0,.05,5.9,6.6,7.3,8.9,10.6,13.1,13.2,14.7,19.5,20.4,24.4,26.3,26.45,27.4,28.55,28.7,30],[.5,.8,.8,.45,.25,.5,.95,1.25,.7,0,0,.7,.55,.35,.0,.9,1.1,0,0])[:,None]
lev=np.sqrt(np.maximum(0,uniform_filter1d(voice**2,4800)));duck=1-.55*np.clip(lev/.10,0,1)
gate=np.interp(now,[0,28.55,28.62,30],[1,1,.55,.0])[:,None]
out=voice[:,None]+(fx*gate+mu)*duck[:,None];out=norm(out,-14.);out=np.tanh(out*1.02/.97)*.97 if abs(out).max()>.95 else out
pk=abs(out).max();out*=min(1,.93/pk);sf.write('mix2.wav',out,R,subtype='PCM_24')
print('LUFS',round(M.integrated_loudness(out),1),'peak',round(abs(out).max(),2));print([(w[0],w[2]) for w in words])
