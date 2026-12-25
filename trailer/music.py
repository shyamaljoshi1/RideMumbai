import sys,subprocess,numpy as np;sys.path.insert(0,'film')
from scipy.signal import butter,sosfilt,fftconvolve
from plan import times
SR=44100;O,T=times();N=int((T+.2)*SR);rng=np.random.default_rng(7);AT={r[2]:r[0] for r in O};B=.6
def bus(): return np.zeros((N,2),np.float32)
def add(b,x,t,g=1,pan=0):
    i=int(t*SR);
    if i<0: x=x[-i:];i=0
    x=x[:max(0,N-i)]
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    b[i:i+len(x)]+=(x*g).astype(np.float32)
def f(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x
def tt(d): return np.arange(int(d*SR))/SR
def env(d,a,r): t=tt(d);return np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(d-t)/r))
hz=lambda m:440*2**((m-69)/12)
def saw(m,d,det=(-.09,-.04,0,.05,.1),hi=None):
    t=tt(d);L=np.zeros(len(t));R=np.zeros(len(t))
    for i,c in enumerate(det):
        w=2*((hz(m+c)*t+rng.random())%1)-1;p=i/(len(det)-1);L+=w*(1-p*.7);R+=w*(.3+p*.7)
    return np.stack([L,R],1)/len(det)
def noise(d): return rng.standard_normal(int(d*SR))
# ---- drums
def kick(): t=tt(.42);return np.sin(2*np.pi*(46*t+ (150-46)/38*(1-np.exp(-38*t))))*np.exp(-t*8.5)+f(noise(.42),2500)*np.exp(-t*260)*.25
def clap():
    t=tt(.32);n=f(noise(.32),900,6500);return n*(sum(np.exp(-np.maximum(0,t-d)*170)*(t>=d) for d in(0,.011,.023))*.45+np.exp(-t*17)*.5)
def hat(op=0): d=.28 if op else .06;return f(noise(d),7500)*np.exp(-tt(d)*(13 if op else 70))
def dayan(p=1): t=tt(.36);w=f(noise(.36),2500)*np.exp(-t*300)*.3;return w+sum(a*np.sin(2*np.pi*k*294*p*t)*np.exp(-t*d) for k,a,d in((1,.6,12),(2,.45,15),(3.02,.25,20),(4.01,.12,28)))
def bayan(): t=tt(.5);return np.sin(2*np.pi*np.cumsum(82+46*np.exp(-((t-.13)/.07)**2)+40*np.exp(-t*60))/SR)*np.exp(-t*7)
def dhol(): t=tt(.4);return np.sin(2*np.pi*(72*t+1.6*(1-np.exp(-40*t))))*np.exp(-t*10)+f(noise(.4),500,2600)*np.exp(-t*42)*.55
def boom(d=3.2): t=tt(d);return np.sin(2*np.pi*(34*t+2.6*(1-np.exp(-9*t))))*np.exp(-t*1.5)+f(noise(d),None,900)*np.exp(-t*7)*.55
def rise(d): t=tt(d)/d;x=noise(d);o=np.zeros(len(x));k=16;S=len(x)//k
def riser(d):
    t=tt(d)/d;n=noise(d);a=f(n,400,1800);b=f(n,2500,9000);s=np.sin(2*np.pi*np.cumsum(180*2**(t*2.6))/SR);return (a*(1-t)+b*t)*t**2.2*.5+s*t**3*.10
KICK,CLAP,DHOL,BAY=kick(),clap(),dhol(),bayan();DAY=[dayan(1),dayan(1.335),dayan(.89)];HAT,HATO=hat(),hat(1)
def pluck(m,d=1.1,br=1.0):   # santoor / sitar-like
    n=int(d*SR);P=SR/hz(m);k=int(P);b=rng.uniform(-1,1,k);y=np.zeros(n);y[:k]=b;g=.996
    for i in range(k,n,k):
        s=y[i-k:i];q=g*(.5*s+.5*np.roll(s,1))[:min(k,n-i)];y[i:i+len(q)]=q
    # tuning error of the integer loop is corrected by resampling
    y=np.interp(np.arange(n)*(k/P) if False else np.arange(n)*((k+.5)/P),np.arange(n),y);y=f(y,hz(m)*.8);return y*np.minimum(1,tt(d)*900)*np.exp(-tt(d)*2.0)*br
def flute(m,d,bend=0):
    t=tt(d);v=np.minimum(1,np.maximum(0,(t-.35)/.4))*.16*np.sin(2*np.pi*5.2*t);ph=2*np.pi*np.cumsum(hz(m+v+bend*np.exp(-t*13)))/SR
    x=np.sin(ph)+.32*np.sin(2*ph)+.10*np.sin(3*ph);return (x+f(noise(d),1500,5000)*.10)*env(d,.09,.22)
D=50 # D3
CH=[(38,[62,65,69,72]),(34,[58,65,69,74]),(41,[60,65,69,72]),(36,[60,64,67,74])]  # Dm7 Bbmaj Fmaj Cadd9
pad,mel,drm,bas,sfx,vox=[bus() for _ in range(6)]
def chord(c,t,d,hi=1400,g=.1,a=.6):
    r,ns=c
    for m in ns+[r+12]: add(pad,f(saw(m,d+.5),120,hi)*env(d+.5,a,.5)[:,None],t,g)
# opening: slow, warm
for i,(t,d) in enumerate([(0,4),(4,3.4),(7.4,3.6),(11,3.2),(14.2,3.4)]): chord(CH[[0,1,2,3,0][i]],t,d,900+120*i,.10,1.2)
for t,m,d,b in [(1.0,69,1.5,-2),(2.6,72,.6,0),(3.2,69,1.6,0),(9.9,74,.8,-2),(10.7,72,1.3,0),(12.1,69,.7,0),(12.8,67,1.1,0),(16.0,65,.5,0),(16.5,69,1.1,-1)]: add(mel,flute(m,d,b),t,.085,-.15)
for i in range(29): add(mel,pluck([62,69,74,77,74,69][i%6],1.2),i*.6+.3,.05,[-.5,.5][i%2])
# card: hit, then night pulse
def hit(t,g=1): add(sfx,boom(),t,.75*g);add(drm,DHOL,t,.7*g);add(sfx,f(noise(2.6),3500)*np.exp(-tt(2.6)*2.2),t,.10*g)
add(sfx,riser(2.2),17.6-2.2,.30);hit(17.6);chord(CH[0],17.6,2.4,700,.09,.05);add(sfx,riser(1.6),20-1.6,.18)
def bassn(m,t,d=.27,g=.34):
    x=saw(m,d,(-.06,.06))*.6+np.sin(2*np.pi*hz(m)*tt(d))[:,None]*.7;add(bas,f(x,30,900)*env(d,.004,.05)[:,None],t,g)
t0=20.0
for b in range(14):
    t=t0+b*B
    for h in range(4): add(mel,pluck([62,65,69,74,72,69][(b*4+h)%6]+12*(h==3),.5),t+h*B/4,.055+.004*b,[-.6,.6][h%2])
    bassn(38 if b<8 else 34,t);bassn(38 if b<8 else 34,t+B/2,g=.2)
    if b%2==0: add(drm,KICK,t,.5)
    if b>=8: add(drm,DAY[b%3],t+B/2,.16,.3);add(drm,BAY,t,.3)
chord(CH[0],20,4.8,1300,.09);chord(CH[1],24.8,3.6,1700,.09)
add(sfx,riser(3.0),28.4-3.0,.34)
# logo
hit(28.4,1.15);chord(CH[2],28.4,2.8,1000,.10,.03);chord(CH[3],31.2,4.4,2000,.11,.6)
for i,(m,d) in enumerate([(77,1.1),(76,.55),(72,.55),(74,1.9)]): add(mel,flute(m,d,-1 if i==0 else 0),31.4+[0,1.1,1.65,2.2][i],.10)
add(sfx,riser(4.0),35.6-4.0,.42)
for i in range(16): add(drm,DHOL,35.6-2.4+i*.15,.10+.030*i)
# groove: 6 beats a bar (two shots), chord per bar
def bar(t,k,lvl,beats=6):
    r,ns=CH[k%4]
    chord((r,ns),t,beats*B,2600+900*lvl,.075+.02*lvl,.03)
    for b in range(beats):
        tb=t+b*B
        add(drm,KICK,tb,.62+.08*lvl)
        if b%3==0: add(drm,DHOL,tb,.55)
        if b%3==1: add(drm,CLAP,tb,.24+.05*lvl)
        if b%3==2: add(drm,CLAP,tb,.16);add(drm,DHOL,tb+B/2,.35)
        for h in range(4):
            if h==2: add(drm,HATO,tb+h*B/4,.10+.02*lvl,.25)
            else: add(drm,HAT,tb+h*B/4,.09,-.25)
        pat=[1,0,2,1, 0,1,2,0, 1,1,0,2][(b%3)*4:(b%3)*4+4]
        for h in range(4): add(drm,DAY[pat[h]],tb+h*B/4,.13 if h else .19,.45)
        add(drm,BAY,tb+B/2,.26,-.3)
        for h,(o,g) in enumerate([(0,.36),(0,.22),(12,.30),(0,.24)]): bassn(r+o,tb+h*B/4,.14,g)
        for h in range(4): add(mel,pluck((ns+[ns[1]+12,ns[2]+12])[(b*4+h)%6]+(12 if lvl else 0),.45),tb+h*B/4,.05+.012*lvl,[-.7,.7][h%2])
    for b in range(beats):   # side-chain
        i=int((t+b*B)*SR);n=int(B*SR);e=1-.62*np.exp(-tt(B)[:n]*9);pad[i:i+n]*=e[:len(pad[i:i+n]),None]
M0=35.6;hit(M0,1.1)
RIFF=[(0,74,.55),(1,77,.28),(1.5,76,.28),(2,74,.55),(3,72,.55),(4,69,.55),(4.5,72,.28),(5,74,.8)]
RIFF2=[(0,77,.8),(1.5,79,.28),(2,81,.55),(3,79,.55),(4,77,.28),(4.5,76,.28),(5,74,.8)]
def lead(t,R,g=.11):
    for b,m,d in R:
        add(mel,flute(m,d*1.05,-1),t+b*B,g);x=saw(m-12,d*1.05,(-.07,.07));add(mel,f(x,200,2400)*env(d*1.05,.02,.12)[:,None],t+b*B,g*.55)
Q=AT['Q1'];k=0;t=M0
while t<Q-.05:
    n=min(6,round((Q-t)/B));bar(t,k,min(1,k/4),n)
    if k>=1 and n==6: lead(t,RIFF if k%2 else RIFF2,.10+.012*k)
    if k in(4,): hit(t,.8)
    t+=n*B;k+=1
# breath
for b in (pad,mel,drm,bas):
    i=int(Q*SR);n=int(.25*SR);b[i:i+n]*=np.linspace(1,0,n)[:,None];b[i+n:]=0
chord(CH[1],Q+.1,2.7,800,.08,.6);chord(CH[3],Q+2.8,2.6,1100,.08,.6)
for i in range(8): add(mel,pluck([70,74,77,81][i%4],1.4),Q+.6+i*.6,.055,[-.5,.5][i%2])
X=AT['X1'];add(sfx,riser(2.4),X-2.4,.5)
for i in range(8): add(drm,DHOL,X-1.2+i*.15,.12+.05*i)
hit(X,1.2);bar(X,0,1.4,6);bar(X+6*B,2,1.4,3);lead(X,[(b,m+0,d) for b,m,d in RIFF2],.16)
for i in range(9): add(drm,DHOL,X+i*B,.5);add(sfx,f(noise(.35),1500)*np.exp(-tt(.35)*14),X+i*B,.07)
L=AT['logo2'];E1=AT['E1']
for b in (pad,mel,drm,bas): i=int(L*SR);n=int(.12*SR);b[i:i+n]*=np.linspace(1,0,n)[:,None];b[i+n:]=0
hit(L,1.35);chord(CH[0],L,1.8,900,.11,.03)
for i,c in enumerate((1,2,3,0)): chord(CH[c],E1+[0,2.4,4.8,7.0][i],2.4 if i<3 else 3.2,2200-300*i,.095,.5)
for i,(m,d) in enumerate([(77,1.1),(76,.55),(72,.55),(74,2.2),(69,.6),(72,.6),(74,2.6)]): add(mel,flute(m,d,-1 if i in(0,3) else 0),E1+[.3,1.4,1.95,2.5,5.0,5.6,6.2][i],.11)
for i in range(15): add(mel,pluck([62,69,74,77,74,69][i%6],1.3),E1+i*.6,.055*(1-i/22),[-.5,.5][i%2])
for i in range(0,12,2): add(drm,KICK,E1+i*.6,.32*(1-i/14));add(drm,BAY,E1+i*.6+.6,.2*(1-i/14),-.3)
# ---- effects
def whoosh(d=.7): t=tt(d);e=np.exp(-((t/d-.55)/.2)**2);return (f(noise(d),250,1600)+f(noise(d),1800,6000)*.4)*e
def drive(d,fr=70,sw=1): # motor passing by with doppler
    t=tt(d);x=t/d;c=.62;fq=fr*(1+.10*sw*np.tanh((c-x)*9));p=2*np.pi*np.cumsum(fq)/SR;y=sum(np.sin(p*k+k*k)/k**.8 for k in range(1,12));y=y*(1+.4*np.sin(p/2))+f(noise(d),None,1200)*2;e=1/(1+((x-c)*7)**2);y=f(y,60,2600)*e*.16
    pan=np.tanh((x-c)*6)*.8;return np.stack([y*np.cos((pan+1)*np.pi/4),y*np.sin((pan+1)*np.pi/4)],1)
def horn(fr=(430,540),d=.32): t=tt(d);return f(sum(np.sign(np.sin(2*np.pi*q*t)) for q in fr),300,3200)*env(d,.01,.04)*.3
def bell(): t=tt(1.2);return sum(a*np.sin(2*np.pi*q*t)*np.exp(-t*d) for q,a,d in((2350,.5,6),(3920,.35,9),(5480,.2,12)))
def waves(d): n=f(noise(d),200,2200);t=tt(d);return n*(.55+.45*np.sin(2*np.pi*t/5.5-1.2))
def city(d): return f(noise(d),70,480)
def fade(x,a,b): return x*env(len(x)/SR,a,b)
add(sfx,fade(waves(4.4),1,.8),0,.09);add(sfx,fade(city(10.6),.8,.8),3.8,.13);add(sfx,fade(waves(3.8),.6,.4),14,.08)
add(sfx,horn(),5.9,.05,.5);add(sfx,horn((390,490),.2),12.9,.04,-.6);add(sfx,bell(),7.9,.05,.2);add(sfx,bell(),8.12,.05,.2)
for q in (4.05,4.35): add(sfx,f(np.sin(2*np.pi*440*tt(.2))+np.sin(2*np.pi*480*tt(.2)),300,3000)*env(.2,.01,.03),q,.05)
add(sfx,fade(city(4.8),.5,.5),20,.10)
add(sfx,drive(2.4,58),AT['B1']-.2,.9);add(sfx,horn((233,294,349),.5),AT['B1']+.4,.10)
add(sfx,drive(2.4,96),AT['B2']-.3,.55);add(sfx,horn((520,655),.12),AT['B2']+.5,.07);add(sfx,horn((520,655),.16),AT['B2']+.68,.07)
add(sfx,fade(waves(4.4),.6,.5),AT['L1'],.06)
tr=f(noise(2.4),90,1500)*np.exp(-((tt(2.4)-1.4)/.6)**2);add(sfx,tr,AT['M2']-.3,.5)
for i in range(9): add(sfx,f(noise(.09),300,2500)*np.exp(-tt(.09)*50),AT['M2']+.6+i*.14+(.05 if i%2 else 0),.28)
add(sfx,horn((311,392,466),.7),AT['M2']+.1,.09);add(sfx,drive(2.2,62),AT['M10']-.2,.8);add(sfx,horn((520,655),.14),AT['M5']+.5,.07)
rn=f(noise(3.8),900,9000);add(sfx,fade(rn,.1,.15),AT['M6'],.075);th=f(noise(3),None,170)*np.exp(-tt(3)*1.4)*np.minimum(1,tt(3)*30);add(sfx,th,AT['M6']+.1,.8);add(sfx,fade(f(noise(.65),900,9000),.05,.05),AT['X5'],.08)
add(sfx,whoosh(),AT['M13']+.05,.35);add(sfx,DHOL,AT['M13']+1.12,.35);add(sfx,bell(),AT['M1']+.1,.06)
for k in('M1','M8','M9','M11','M16','M15','X2','X7','X4','X9','X8'): add(sfx,whoosh(.5),AT[k]-.27,.16,rng.uniform(-.5,.5))
add(sfx,drive(1.0,80),AT['X3']-.35,.6);add(sfx,drive(1.0,58),AT['X6']-.35,.6)
add(sfx,fade(waves(5.6),.4,.6),Q,.09)
add(sfx,bell(),E1+7.6,.045,.2);add(sfx,bell(),E1+7.82,.045,.2)
KN=AT['M14']+1.1   # moment of contact, checked against the frames
add(sfx,DHOL+f(noise(.4),200,1200)*np.exp(-tt(.4)*30)*.6,KN,.75)
# ---- voices
raw=subprocess.run(['ffmpeg','-v','error','-i','game/models/voices.mp3','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout;V=np.frombuffer(raw,np.float32)
import re;J=open('game/js/lines.js').read();LN={m[0]:(float(m[1]),float(m[2])) for m in re.findall(r'"(\w+)": \["\w+", ([\d.]+), ([\d.]+)',J)};NEW=np.load('film/new.npz')
def line(k):
    if k in NEW: x=NEW[k];return np.interp(np.arange(int(len(x)*2))/2,np.arange(len(x)),x)
    a,d=LN[k];return V[int(a*SR):int((a+d+.05)*SR)]
from plan import TALK
for k,t,ph in TALK(AT):
    x=line(k);x=f(x,380,3000)*1.35 if ph else f(x,90);add(vox,x,t,1.05 if k!='x2' else .9)
# ---- room and mix
ir=noise(2.4)[:,None]*np.exp(-tt(2.4)*2.9)[:,None]*np.array([[1,1]]);ir=np.stack([f(noise(2.4),250,5200)*np.exp(-tt(2.4)*2.8) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
rev=lambda b:np.stack([fftconvolve(b[:,c],ir[:,c])[:N] for c in(0,1)],1)
duck=np.ones(N);v=np.abs(vox).max(1);e=np.maximum.reduceat(v,np.arange(0,N,2205));e=np.convolve(np.repeat(e>.02,2205)[:N].astype(float),np.ones(9000)/9000,'same');duck=1-.5*e
music=pad+mel*1.0+bas+drm*.92;music=music+rev(pad*.25+mel*.55+drm*.07)*.55
mix=(music+sfx*.8+rev(sfx)*.10)*duck[:,None]+vox*1.1+rev(vox)*.05
# loudness follows the reference's shape: quiet opening, steady montage, strongest at the end
g=np.interp(np.arange(N)/SR,[0,17.5,17.6,28.3,28.5,35.5,35.6,Q,Q+.3,X-.1,X,L,E1,T],[.95,.95,1,1,1,.95,.80,.86,1.0,1.0,.98,1.0,1.0,.9]);mix*=g[:,None]
mix=f(mix,28);mix=np.tanh(mix*1.5)/1.5;mix[-int(1.3*SR):]*=np.linspace(1,0,int(1.3*SR))[:,None]**1.3
pk=np.abs(mix).max();mix*=.89/pk
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','film/mix.wav'],input=mix.astype(np.float32).tobytes(),check=True)
db=lambda a:round(float(20*np.log10(np.sqrt((a**2).mean())+1e-9)),1)
for a,b in [(0,17.5),(17.6,20),(20,28),(28.4,31),(31.2,35.5),(35.6,50),(50,Q),(Q+.4,X-.5),(X,L),(L,E1),(E1,T)]: print(round(a,1),round(b,1),db(mix[int(a*SR):int(b*SR)]),'max',round(float(np.abs(mix[int(a*SR):int(b*SR)]).max()),2))
