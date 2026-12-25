# comp.py [start end] [step]  -> film/o/%05d.jpg ; graded frames with motion blur, titles, dissolves
import sys,os,glob;sys.path.insert(0,'film')
import numpy as np,cv2
from plan import times,TALK,SUBS,FPS
cv2.setNumThreads(1);W,H=1920,1080;O,T=times();NF=round(T*FPS);AT={r[2]:r[0] for r in O}
GAIN={'A3':1.28,'B2':1.12,'M4':1.25,'M12':1.12,'M6':1.18,'M7':1.25,'X5':1.15,'Q1':1.22,'X8':1.35,'M14':1.05}
png=lambda k:cv2.imread(f'film/card_{k}.png',-1).astype(np.float32)/255
CARD={k:png(k) for k in ['present','logo','over','end']+['s_'+k for k in SUBS]}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);R=np.hypot((xx-W/2)/W,(yy-H/2)/H*.75);VIG=(1-.55*np.clip(R-.22,0,1)**1.4)[...,None]
SL=(np.array([58,46,40],np.float32)/255*(1-.55*np.clip(R*1.5,0,1)[...,None]))   # dark slate, BGR
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def raw(k,i):
    d=f'film/f/{k}';n=len(glob.glob(d+'/*.jpg'));return cv2.imread(f'{d}/{max(0,min(n-1,i)):04d}.jpg') if n else np.full((H,W,3),40,np.uint8)
def blur(k,i):
    a=raw(k,i)
    if i<1: return a.astype(np.float32)/255
    p=raw(k,i-1);s=4;g=lambda q:cv2.cvtColor(cv2.resize(q,(W//s,H//s),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    fl=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST).calc(g(a),g(p),None);fl=cv2.GaussianBlur(fl,(0,0),2)*s;m=np.hypot(fl[...,0],fl[...,1])
    if np.percentile(m,95)<2.5: return a.astype(np.float32)/255
    fl*=np.minimum(1,70/np.maximum(m,1e-3))[...,None];fl=cv2.resize(fl,(W,H));o=np.zeros((H,W,3),np.float32);K=7
    for j in range(K):
        u=(j/(K-1)-.5)*.5;o+=cv2.remap(a,xx+fl[...,0]*u,yy+fl[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o/K/255
def grade(x,k):
    x=x*GAIN.get(k,1.0);sm=cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(np.clip(sm-.62,0,1),(0,0),9);x=x+cv2.resize(b,(W,H))*np.array([.32,.42,.60],np.float32)
    x=np.where(x>.8,.8+.2*(1-np.exp(-(x-.8)/.2)),x);x=np.clip(x,0,1);x=x+.16*(x*x*(3-2*x)-x)          # soft shoulder, gentle S
    l=x@np.array([.11,.59,.30],np.float32);l3=l[...,None];x=l3+(x-l3)*1.10
    sh=(1-l3)**2.2;hi=l3**1.5;x=x+sh*np.array([.030,.006,.016],np.float32)+hi*np.array([-.045,.004,.028],np.float32)  # violet shade, amber light
    return np.clip(x*VIG,0,1)
def over(x,c,a,z=1.0,dy=0):
    if a<=0: return x
    if z!=1 or dy: c=cv2.warpAffine(c,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)+dy]]),(W,H),flags=cv2.INTER_LINEAR)
    al=c[...,3:]*a;return x*(1-al)+c[...,:3]*al
def card(k,u,t,d):
    x=SL.copy()
    if k=='present': return over(x,CARD['present'],ss(t/.35),1+.035*u)
    z=1+.05*u if k=='logo' else 1.16-.10*(1-np.exp(-t*3.2))+.02*u;return over(x,CARD['logo'],1 if k=='logo2' else ss(t/.12+.3),z)
def seg(j,t):
    s,k,i,d,op=O[j];q=t-s
    if k=='card': return card(i,q/d,q,d)
    x=grade(blur(i,int(round(q*FPS))),i)
    if op.get('title')=='logo': x=over(x,CARD['over'],1-ss((q-2.7)/.9),1.05+.03*q/d)
    if op.get('title')=='end': x=over(x,CARD['end'],ss((q-1.0)/.8),1+.012*q/d)
    return x
def frame(n):
    t=n/FPS+1e-4;j=max(i for i,r in enumerate(O) if r[0]<=t);s,k,i,d,op=O[j];q=t-s;x=seg(j,t)
    if op.get('din') and q<op['din']:
        p=O[j-1];b=card(p[2],1+q/p[3],p[3]+q,p[3]);
        if i=='L1': a=ss(q/op['din']);y=over(SL.copy(),CARD['logo'],1,1.05);x=x*a+y*(1-a)
        else: a=ss(q/op['din']);x=x*a+b*(1-a)
    if op.get('fin') and q<op['fin']: x=x*ss(q/op['fin'])
    if op.get('fout') and d-q<op['fout']: x=x*ss((d-q)/op['fout'])
    if i=='A5' and d-q<.35: x=x*ss((d-q)/.35)
    for key,tt,_ in TALK(AT):
        L={'b1':2.3,'n1':2.6,'n2':1.8,'x2':.94,'j4':1.6,'j5':2.6}[key]
        if tt-.05<=t<tt+L: x=over(x,CARD['s_'+key],ss((t-tt+.05)/.12)*ss((tt+L-t)/.15))
    x=x*255+np.random.default_rng(n).standard_normal((H//2,W//2,1),np.float32).repeat(2,0).repeat(2,1)*1.6
    x[:60]=0;x[H-60:]=0;return np.clip(x+.5,0,255).astype(np.uint8)
def job(n): cv2.imwrite(f'{OUT}/{n:05d}.jpg',frame(n),[cv2.IMWRITE_JPEG_QUALITY,96])
OUT='film/o'
if __name__=='__main__':
    a=sys.argv;s=float(a[1]) if len(a)>1 else 0;e=float(a[2]) if len(a)>2 else T;st=int(a[3]) if len(a)>3 else 1;NP=int(a[4]) if len(a)>4 else 4
    os.makedirs(OUT,exist_ok=True);L=[n for n in range(round(s*FPS),min(NF,round(e*FPS)),st)]
    from multiprocessing import Pool
    with Pool(NP) as p: p.map(job,L,chunksize=8)
    print(len(L),NF)
