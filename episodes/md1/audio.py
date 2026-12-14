import wave, subprocess, numpy as np
SR=44100; rng=np.random.default_rng(3)
D=[5.63,9.81,17.45,25.98,8.02,21.42,19.2]; S=[]; a=1.0
for d in D: S.append(a); a+=d+0.35
END=a; TOTAL=round(a+3.6,1); N=int(SR*(TOTAL+1))
def T(sec): return np.arange(int(SR*sec))/SR
def lp(x,c):
    c=np.broadcast_to(c,x.shape); k=np.exp(-2*np.pi*c/SR); y=np.empty_like(x); acc=0.0
    for i in range(len(x)): acc=(1-k[i])*x[i]+k[i]*acc; y[i]=acc
    return y
def env(sec,a,r,c=2.0):
    t=T(sec); return np.clip(t/max(a,1e-4),0,1)*np.clip((sec-t)/max(r,1e-4),0,1)**c
mus=np.zeros((N,2)); fx=np.zeros((N,2))
def add(buf,at,sig,g=1.0,pan=0.0):
    i=int(at*SR)
    if i<0 or i>=N: return
    sig=sig[:N-i]; buf[i:i+len(sig),0]+=sig*g*(1-max(pan,0)); buf[i:i+len(sig),1]+=sig*g*(1+min(pan,0))
def note(m): return 440*2**((m-69)/12)
# ---- sfx ----
def whoosh(sec=.8,lo=300,hi=5000):
    t=T(sec); n=rng.standard_normal(len(t)); sw=lo+hi*np.sin(np.pi*t/sec)**2; return (lp(n,sw)-lp(n,sw*.25))*env(sec,.35,.4)
def riser(sec):
    t=T(sec); n=rng.standard_normal(len(t)); return (lp(n,200+7000*(t/sec)**2)*.8+np.sin(2*np.pi*np.cumsum(150+700*(t/sec)**2)/SR)*.3)*(t/sec)**1.7*env(sec,.05,.03,1)
def impact(sec=2.2):
    t=T(sec); return np.sin(2*np.pi*np.cumsum(85*np.exp(-t*3)+36)/SR)*np.exp(-t*2)+lp(rng.standard_normal(len(t)),2600)*np.exp(-t*12)*.7
def shatter():
    sec=1.4; t=T(sec); x=(rng.standard_normal(len(t))-lp(rng.standard_normal(len(t)),3000))*np.exp(-t*9)*.9
    for _ in range(26):
        st=rng.uniform(0,.7); f=rng.uniform(2500,9000); k=T(.25); g=np.sin(2*np.pi*f*k)*np.exp(-k*rng.uniform(18,40))*rng.uniform(.15,.5); i=int(st*SR); x[i:i+len(g)]+=g[:len(x)-i]
    return x
def ding(f,sec=1.0):
    t=T(sec); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*d) for m,a,d in [(1,1,4),(2.01,.4,6),(2.99,.2,9)])*env(sec,.004,.2,1)
def pop(f=520):
    t=T(.16); return np.sin(2*np.pi*np.cumsum(f*1.8*np.exp(-t*25)+f)/SR)*np.exp(-t*30)
def hit():
    t=T(.5); return np.sin(2*np.pi*np.cumsum(140*np.exp(-t*14)+50)/SR)*np.exp(-t*8)+lp(rng.standard_normal(len(t)),4000)*np.exp(-t*40)*.6
def liquid(sec=1.2,down=True):
    t=T(sec); f=(900*np.exp(-t*2.2)+120) if down else (120+900*(t/sec)**2); w=np.sin(2*np.pi*np.cumsum(f*(1+.08*np.sin(2*np.pi*9*t)))/SR); return (w*.6+lp(rng.standard_normal(len(t)),f*2)*.5)*env(sec,.08,.5)
def shimmer(sec=1.4):
    t=T(sec); return sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))*np.exp(-t*2.5) for f in (1760,2217,2637,3520,4186))*env(sec,.25,.6,1)*.3
V=lambda i,x:S[i]+x
add(fx,.1,riser(.8),.5); add(fx,.9,impact(1.8),.7)
for i in range(10): add(fx,V(0,.4+i*.09),pop(500+i*60),.12)
add(fx,V(0,1.28),hit(),.9); add(fx,V(0,2.4),whoosh(.8),.35)
for i in range(4): add(fx,V(0,3.7+i*.25),pop(300),.25,(-.4 if i%2 else .4))
add(fx,S[1]-.5,whoosh(1.0),.45); add(fx,V(1,.1),shimmer(1.4),.4); add(fx,V(1,.6),pop(600),.35); add(fx,V(1,4.18),whoosh(.7),.35)
add(fx,V(1,7.6),riser(.78),.55); add(fx,V(1,8.38),impact(2.0),.9); add(fx,V(1,8.9),ding(988),.4)
add(fx,S[2]-.5,whoosh(1.0),.45); add(fx,V(2,3.5),pop(700),.3); add(fx,V(2,4.34),ding(660),.35); add(fx,V(2,5.56),ding(880),.35)
for i in range(30):
    x=6.8+((i/30)**.7)*1.6
    add(fx,V(2,x),pop(1300+rng.uniform(-200,200)),.08)
add(fx,V(2,9.7),pop(500),.35); add(fx,V(2,11.24),pop(620),.35); add(fx,V(2,11.8),riser(.54),.5); add(fx,V(2,12.34),impact(1.8),.9)
for i in range(5): add(fx,V(2,13.8+i*.22),pop(440*2**(i/8)),.3)
add(fx,V(2,15.66),whoosh(.7),.4)
add(fx,S[3]-.5,whoosh(1.0),.45); add(fx,V(3,.54),hit(),.9); add(fx,V(3,1.74),whoosh(.7),.35); add(fx,V(3,2.9),whoosh(.8),.35,.4)
add(fx,V(3,4.6),liquid(1.2,True),.35); add(fx,V(3,6.2),hit(),.8)
add(fx,V(3,7.2),pop(520),.35); add(fx,V(3,8.9),whoosh(1.6),.3,-.5); add(fx,V(3,11.16),pop(620),.35); add(fx,V(3,12.5),ding(740),.35)
add(fx,V(3,13.3),riser(.58),.6); add(fx,V(3,13.88),impact(2.2),1.0)
add(fx,V(3,15.42),whoosh(.7),.35,.5); add(fx,V(3,15.7),whoosh(.7),.35,-.5); add(fx,V(3,18.6),ding(660),.4,.4); add(fx,V(3,20.7),ding(880),.4,-.4)
add(fx,V(3,22.6),liquid(1.0,False),.4); add(fx,V(3,24.38),shimmer(1.6),.5)
add(fx,S[4]-.5,whoosh(1.0),.45); add(fx,V(4,2.5),riser(2.3),.35); add(fx,V(4,5.2),hit(),.7)
for i in range(10): add(fx,V(4,5.3+i*.04),ding(1320+i*30,.6),.08)
add(fx,V(4,5.62),impact(1.8),.9); add(fx,V(4,7.1),whoosh(.7),.4)
add(fx,S[5]-.5,whoosh(1.0),.45); add(fx,V(5,.9),shimmer(1.6),.5); add(fx,V(5,3.6),hit(),.5); add(fx,V(5,4.78),ding(988),.4)
add(fx,V(5,8.2),whoosh(.9),.4)
for i in range(6): add(fx,V(5,8.5+i*.12),pop(600+i*50),.25)
add(fx,V(5,9.9),liquid(.9,False),.35)
for x in (10.84,14.94,17.44): add(fx,V(5,x),ding(880),.35)
for x in (13.38,16.5,19.84): add(fx,V(5,x),hit(),.8)
add(fx,S[6]-.5,whoosh(1.0),.45); add(fx,V(6,.0),shimmer(1.6),.45); add(fx,V(6,3.0),hit(),.6); add(fx,V(6,4.42),ding(1175),.45)
add(fx,V(6,7.2),whoosh(.9),.4); add(fx,V(6,8.78),pop(500),.35); add(fx,V(6,8.9),pop(620),.35)
add(fx,V(6,11.56),hit(),.8); add(fx,V(6,12.62),hit(),.8); add(fx,V(6,13.96),whoosh(.7),.35); add(fx,V(6,16.0),pop(700),.4)
add(fx,END-.8,riser(.8),.6); add(fx,END,impact(2.6),1.0); add(fx,END+.3,pop(600),.4); add(fx,END+.2,shimmer(2.2),.5)
# ---- music: Dm Bb F C, 96 bpm ----
BPM=96; beat=60/BPM; bar=beat*4; chords=[[50,57,62,65],[46,53,58,62],[41,48,57,60],[48,55,60,64]]
def pad(ms,sec):
    t=T(sec); s=np.zeros(len(t))
    for m in ms:
        f=note(m)
        for dt in (-.15,0,.15): ph=2*np.pi*f*(1+dt/100)*t; s+=np.sin(ph)+.3*np.sin(2*ph)+.12*np.sin(3*ph)
    return lp(s,1200)*env(sec,.8,1.0,1.4)/(len(ms)*3)
def pluck(f,sec=.4):
    t=T(sec); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t*8)*env(sec,.003,.05,1)
def kick():
    t=T(.4); return np.sin(2*np.pi*np.cumsum(120*np.exp(-t*20)+42)/SR)*np.exp(-t*8)
def hat():
    t=T(.05); n=rng.standard_normal(len(t)); return (n-lp(n,7000))*np.exp(-t*80)
def clap():
    t=T(.18); n=rng.standard_normal(len(t)); return (lp(n,3500)-lp(n,800))*np.exp(-t*28)
LOGO=END
b=0
while b*bar<TOTAL:
    st=b*bar; ch=chords[b%4]
    if st>=LOGO-bar*.5:
        add(mus,LOGO,pad([50,57,62,66,69],TOTAL-LOGO+1),.9); t=T(4); add(mus,LOGO,np.sin(2*np.pi*note(38)*t)*env(4,.02,2.5),.5); break
    add(mus,st,pad(ch,bar*1.2),.6)
    t=T(bar*.95); sub=np.sin(2*np.pi*note(ch[0]-12)*t)
    if st<S[1]: add(mus,st,sub*env(bar*.95,.3,1.5),.35)
    else:
        for k in range(8): add(mus,st+k*beat/2,np.sin(2*np.pi*note(ch[0]-12)*T(beat*.45))*env(beat*.45,.01,.15),.3)
    if st>=S[1]-bar*.5:
        arp=[ch[1]+12,ch[2]+12,ch[3]+12,ch[2]+12,ch[1]+24,ch[3]+12,ch[2]+12,ch[3]+12]
        for k,m in enumerate(arp): add(mus,st+k*beat/2,pluck(note(m)),.2,.4 if k%2 else -.4)
    if S[1]-.2<=st<END-bar*.6:
        for k in range(4):
            add(mus,st+k*beat,kick(),.55); add(mus,st+k*beat+beat/2,hat(),.13)
            if k in (1,3): add(mus,st+k*beat,clap(),.22)
        if st>=S[3]:
            for k in range(8): add(mus,st+k*beat/2+beat/4,hat(),.06)
    b+=1
def save(name,x):
    x=x/ (np.max(np.abs(x)) or 1)*.89
    with wave.open(name,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x[:int(SR*TOTAL)]*32767).astype(np.int16).tobytes())
save('music.wav',mus); save('fx.wav',fx)
ins=['-i','music.wav','-i','fx.wav']; f=[]; labs=[]
for i in range(7):
    subprocess.run(['ffmpeg','-v','error','-y','-i','vo/'+['scene-1-hook','scene-2-intro','scene-3-traditional','scene-4-real-problem','scene-5-what-if','scene-6-exception','scene-7-closing'][i]+'.m4a','-af','highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-16:TP=-2:LRA=7','-ar','44100','-ac','2',f'vo{i}.wav'],check=True)
    ins+=['-i',f'vo{i}.wav']; ms=int(S[i]*1000); f.append(f'[{i+2}:a]adelay={ms}|{ms}[v{i}]'); labs.append(f'[v{i}]')
f.append(''.join(labs)+f'amix=inputs=7:normalize=0,apad=whole_dur={TOTAL},asplit=2[vo][sc]')
f.append('[0:a]volume=-13dB[m0];[m0][sc]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=450[m]')
f.append(f'[1:a]volume=-9dB[fx];[vo][m][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-1.8}:d=1.8,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[out]')
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(f),'-map','[out]','-ac','2','mix.wav'],check=True)
print('ok')
