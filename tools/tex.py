import numpy as np
from scipy import ndimage as nd
from PIL import Image
N=512; rs=np.random.RandomState(5); OUT='game/tex/'
yy,xx=np.mgrid[0:N,0:N].astype(np.float32); U=(xx+.5)/N*3.2; Vv=(1-(yy+.5)/N)*3.05
def noise(scale,oct=4,seed=0,ax=1,ay=1):
    r=np.random.RandomState(seed); o=np.zeros((N,N),np.float32); a=1;t=0
    for k in range(oct):
        nx=max(2,int(scale*ax*2**k)); ny=max(2,int(scale*ay*2**k)); 
        if nx>N or ny>N: break
        g=r.rand(ny,nx).astype(np.float32); g=np.pad(g,2,mode='wrap'); z=nd.map_coordinates(g,[(yy+.5)/N*ny+1.5,(xx+.5)/N*nx+1.5],order=2,mode='wrap'); o+=a*z; t+=a; a*=.55
    return o/t
fine=nd.gaussian_filter(rs.rand(N,N),.6,mode='wrap').astype(np.float32)-.5
class M:
    def __init__(s,col=(205,198,186),paint=1,rough=.9,bump=.6):
        s.c=np.ones((N,N,3),np.float32)*np.array(col,np.float32); s.p=np.full((N,N),float(paint),np.float32); s.h=(noise(24,4,1)*.004+fine*.003)*bump; s.r=np.full((N,N),rough,np.float32); s.ao=np.ones((N,N),np.float32)
        s.c*=(.94+.12*noise(5,5,2))[...,None]
    def rect(s,u0,v0,u1,v1,h=None,col=None,paint=0,rough=.8,add=False,soft=0):
        m=(U>=u0)&(U<u1)&(Vv>=v0)&(Vv<v1)
        if h is not None: s.h[m]=h+(s.h[m] if add else 0)
        if col is not None: s.c[m]=np.array(col,np.float32)*(1+fine[m][:,None]*.10); s.p[m]=paint; s.r[m]=rough
        return m
    def glass(s,u0,v0,u1,v1,h=-.12): s.rect(u0,v0,u1,v1,h,(26,32,36),0,.05)
    def shade(s,u0,u1,v,d,a=.6): m=(U>=u0-.02)&(U<u1+.02)&(Vv<v)&(Vv>v-d); s.ao[m]*=1-a*(1-(v-Vv[m])/d)**1.2
    def corr(s,u0,v0,u1,v1,pitch,d,horiz=False): m=(U>=u0)&(U<u1)&(Vv>=v0)&(Vv<v1); s.h[m]+=d*np.sin((Vv if horiz else U)[m]*2*np.pi/pitch)
    def out(s):
        gx=np.roll(s.h,-1,1)-np.roll(s.h,1,1); gy=np.roll(s.h,1,0)-np.roll(s.h,-1,0); k=N/3.2/2; n=np.stack([-gx*k,-gy*k,np.ones_like(gx)],-1); n[...,:2]=np.clip(n[...,:2],-2,2); n/=np.linalg.norm(n,axis=-1,keepdims=True)
        ao=s.ao.copy()
        for r,w in((4,.5),(14,.8),(36,.7)): ao*=np.clip(1-np.maximum(nd.gaussian_filter(s.h,r,mode='wrap')-s.h,0)*w*9,.35,1)
        A=np.dstack([s.c.clip(0,255),s.p*255]).astype(np.uint8); B=np.dstack([n[...,0]*127+128,n[...,1]*127+128,ao*255,s.r*255]).clip(0,255).astype(np.uint8); return A,B
AL=(196,198,200);BR=(92,62,42);DK=(38,36,34);W=(232,230,224)
def window(m,u0,v0,u1,v1,frame=AL,mull=2,grill=None,sill=True,hood=True):
    m.rect(u0-.06,v0-.06,u1+.06,v1+.06,.0); m.glass(u0,v0,u1,v1)
    f=.045
    for a,b,c,d in((u0,v0,u0+f,v1),(u1-f,v0,u1,v1),(u0,v0,u1,v0+f),(u0,v1-f,u1,v1)): m.rect(a,b,c,d,-.07,frame,0,.45)
    for i in range(1,mull): x=u0+(u1-u0)*i/mull; m.rect(x-.022,v0,x+.022,v1,-.06,frame,0,.45)
    m.shade(u0,u1,v1,.55,.65)
    if grill:
        for x in np.arange(u0+.1,u1-.02,.115): m.rect(x,v0,x+.016,v1,-.02,grill,0,.6)
        for y in np.arange(v0+.2,v1-.02,.3): m.rect(u0,y,u1,y+.02,-.015,grill,0,.6)
    if sill: m.rect(u0-.12,v0-.13,u1+.12,v0-.05,.07,(178,172,162),.6); m.shade(u0-.12,u1+.12,v0-.13,.12,.4)
    if hood: m.rect(u0-.2,v1+.10,u1+.2,v1+.20,.30,(188,182,172),.7); m.shade(u0-.2,u1+.2,v1+.10,.75,.5)
def ac(m,u,v):
    m.rect(u,v,u+.82,v+.56,.28,(222,222,214),0,.5); c=(U-u-.36)**2+(Vv-v-.28)**2
    m.c[c<.225**2]=(70,72,74); m.h[c<.225**2]=.25; ring=(np.sin(np.sqrt(c)*160)>.2)&(c<.225**2); m.c[ring]=(150,152,150); m.rect(u-.02,v-.05,u+.86,v,.2,(120,110,100)); m.shade(u,u+.82,v,.45,.45)
def pipe(m,u,r=.05,col=(150,148,142)): 
    q=(U>u-r)&(U<u+r); m.h[q]=.09*np.sqrt(np.clip(1-((U[q]-u)/r)**2,0,1)); m.c[q]=col; m.p[q]=.4; m.ao[(U>u+r)&(U<u+r+.07)]*=.75
def band(m): m.rect(0,2.93,3.2,3.05,.05,(186,180,170),.85)
L=[]
m=M((176,150,128),1); b=((Vv/.075).astype(int)%2)*.115; j=((Vv%.075)<.012)|(((U+b)%.23)<.012); m.h-=j*.01; m.c[j]*=.86; m.rect(.5,0,1.35,1.95,-.05,(70,92,110),0,.7); m.rect(.55,.95,1.3,1.0,-.03,(50,66,80)); window(m,2.0,1.0,2.75,1.75,BR,2,(60,60,62),False,False); m.rect(0,2.3,3.2,2.38,.35,(120,118,116)); m.shade(0,3.2,2.3,.7,.7); L.append(m)
m=M((150,158,166),.9,.55); m.corr(0,0,3.2,3.05,.09,.012); rust=noise(6,5,9)>.60; m.c[rust]=m.c[rust]*.4+np.array([122,72,44])*.6; m.rect(1.7,0,2.5,1.9,-.02,(104,84,62)); window(m,.4,1.1,1.05,1.7,BR,1,(50,50,50),False,False); L.append(m)
m=M(); window(m,.95,.75,2.25,2.15,BR,2,None)
for u in(.42,2.27): 
    m.rect(u,.75,u+.5,2.15,.05,(84,104,84),0,.75)
    for y in np.arange(.82,2.1,.07): m.rect(u+.05,y,u+.45,y+.03,.02,(64,82,66))
band(m); L.append(m)
m=M((120,108,96),.6); m.h[:]=-.5; m.ao*=.5; m.rect(.35,0,1.2,2.05,-.55,(74,96,96),0,.7); m.glass(1.7,.9,2.6,1.9,-.55); m.rect(0,0,3.2,.12,.05,(170,160,148),.8); 
for x in np.arange(.0,3.2,.115): m.rect(x,.12,x+.028,.95,.02,(96,70,52),0,.7)
m.rect(0,.95,3.2,1.03,.05,(104,72,50)); m.rect(0,0,.16,3.05,.05,(182,170,154),1); m.rect(0,2.7,3.2,3.05,.05,(182,170,154),1); m.shade(0,3.2,2.7,1.0,.7); L.append(m)
m=M(); window(m,.55,.85,2.05,2.15,AL,3,(228,226,220)); ac(m,2.25,.55); pipe(m,3.12); band(m); L.append(m)
m=M(); m.rect(.35,0,2.85,2.7,-.4,(86,80,74),.4); m.ao[(U>.35)&(U<2.85)&(Vv<2.7)]*=.62; m.glass(1.0,.0,2.3,2.15,-.42); m.rect(.3,0,2.9,.95,.06,(206,198,186),1); 
for x in np.arange(.4,2.85,.13): m.rect(x,.95,x+.018,2.7,.03,(216,214,208),0,.6)
for y in(1.4,1.85,2.3): m.rect(.35,y,2.85,y+.022,.035,(216,214,208),0,.6)
cl=[(168,40,48),(230,226,214),(44,88,150),(222,160,40),(60,120,88)]
for i,c in enumerate(cl): m.rect(.5+i*.45,1.0+.08*(i%3),.88+i*.45,1.72,-.05,c,0,.95)
m.shade(.35,2.85,2.7,.6,.6); band(m); L.append(m)
m=M(); window(m,.7,1.35,1.25,2.1,AL,1,(200,198,190),True,True); pipe(m,2.0,.06); pipe(m,2.2,.035,(110,112,112)); pipe(m,2.75,.06); m.rect(1.9,1.4,2.8,1.46,.05,(150,148,142)); band(m); L.append(m)
m=M(); window(m,.6,.8,2.6,2.2,(70,60,54),3,None); band(m); L.append(m)
m=M((214,210,202)); m.rect(.2,0,3.0,2.75,-.5,(110,106,100),.5); m.ao[(U>.2)&(U<3)&(Vv<2.75)]*=.6; m.glass(.5,0,2.7,2.35,-.5); m.rect(1.58,0,1.63,2.35,-.45,(60,60,62)); m.rect(.15,0,3.05,.12,.12,(214,210,202),1); m.rect(.2,.12,3.0,1.05,.08,(104,128,132),0,.12); m.rect(.15,1.05,3.05,1.10,.1,(170,172,174),0,.35); m.shade(.2,3.0,2.75,.8,.6); L.append(m)
m=M((214,210,202)); window(m,.35,.55,2.85,2.45,(64,66,70),3,None,False,False); m.rect(0,2.8,3.2,3.05,.04,(200,196,188),1); L.append(m)
m=M((40,58,66),0,.06,.05); m.c*=1; m.r[:]=.05; m.h[:]=0; m.rect(0,0,3.2,.85,0,(44,54,60),0,.12)
for u in(0,1.6,3.16): m.rect(u-.025,0,u+.035,3.05,.05,(126,132,136),0,.35)
for v in(0,.85,3.0): m.rect(0,v,3.2,v+.05,.04,(126,132,136),0,.35)
L.append(m)
m=M((200,198,192)); m.rect(0,.95,3.2,2.45,-.1,(28,36,42),0,.05); 
for u in(0,.8,1.6,2.4): m.rect(u,.95,u+.05,2.45,-.05,(90,92,94),0,.4)
m.shade(0,3.2,2.45,.35,.5); m.rect(0,2.45,3.2,2.55,.1,(200,198,192),1); L.append(m)
def stone(col): 
    m=M(col,.35,.92,1); r=(Vv/.38).astype(int); j=((Vv%.38)<.014)|(((U+r%2*.4)%.8)<.014); m.h-=j*.015; m.c*=(.86+.3*np.random.RandomState(4).rand(12,8)[r%12,((U+r%2*.4)/.8).astype(int)%8])[...,None]; m.c[j]*=.72; return m
def arch(m,u0,u1,v0,vs,h,col,rough=.05,frame=None):
    c=(u0+u1)/2;R=(u1-u0)/2; q=(U>u0)&(U<u1)&(Vv>v0)&((Vv<vs)|((U-c)**2+(Vv-vs)**2<R*R)); o=((U>u0-.16)&(U<u1+.16)&(Vv>v0)&((Vv<vs)|((U-c)**2+(Vv-vs)**2<(R+.16)**2)))&~q
    m.c[o]=np.array((206,186,152))*(1+fine[o][:,None]*.12); m.h[o]=.06; m.c[q]=col; m.h[q]=h; m.r[q]=rough; m.p[q]=0; m.ao[q]*=np.clip(.45+.4*(vs+R-Vv[q])/1.2,.4,1); return q
m=stone((170,142,108)); q=arch(m,.75,2.45,.6,1.7,-.28,(28,30,32)); 
for u in(1.15,1.58,2.01): k=q&(abs(U-u)<.03); m.c[k]=BR; m.h[k]=-.2; m.r[k]=.7
k=q&(abs(Vv-1.7)<.04); m.c[k]=BR; m.h[k]=-.2; m.r[k]=.7; m.rect(.5,.45,2.7,.58,.14,(196,176,142),.3); m.rect(0,2.82,3.2,3.05,.16,(196,176,142),.3); m.shade(0,3.2,2.82,.3,.4); L.append(m)
m=stone((156,130,100)); arch(m,.35,2.85,0,1.55,-.6,(44,38,34),.9); m.rect(0,2.9,3.2,3.05,.16,(196,176,142),.3); L.append(m)
m=M((158,164,168),.8,.5,.3); m.corr(0,0,3.2,3.05,.2,.02); r=noise(4,5,11,1,.3)>.6; m.c[r]=m.c[r]*.55+np.array([118,74,48])*.45; L.append(m)
m=M(); band(m); L.append(m)
def shop(col,inside,fn=None,signcol=(200,40,30)):
    m=M(); m.rect(.1,0,3.1,2.3,-.45,inside,0,.85); m.rect(0,2.3,3.2,3.05,.14,signcol,0,.5); 
    if fn: fn(m)
    m.shade(.1,3.1,2.3,1.3,.55); m.rect(0,0,.1,2.3,.03,col,.6); m.rect(3.1,0,3.2,2.3,.03,col,.6); return m
def shut(c):
    def f(m): m.rect(.1,0,3.1,2.3,-.06,c,0,.5); m.corr(.1,0,3.1,2.3,.095,.011,True); q=(noise(9,4,21)>.6)&(m.h<-.02); m.c[q]*=.8
    return f
L.append(shop((160,150,140),(0,0,0),shut((118,130,142)))); L.append(shop((160,150,140),(0,0,0),shut((74,104,128)),(30,70,140)))
def kirana(m):
    r=np.random.RandomState(8)
    for y in np.arange(.95,2.2,.31):
        m.rect(.15,y-.03,3.05,y,-.3,(120,90,60)); u=.18
        while u<2.95: w=r.uniform(.07,.17); m.rect(u,y,min(u+w,3.02),y+r.uniform(.15,.26),-.33,r.randint(50,235,3),0,.4); u+=w+.012
    m.rect(.15,0,3.05,.85,-.05,(150,120,84),0,.5); 
    for i in range(7): m.rect(.3+i*.38,.86,.58+i*.38,1.1,-.02,r.randint(90,240,3),0,.3)
L.append(shop((200,190,170),(92,80,66),kirana))
def cloth(m):
    r=np.random.RandomState(12)
    for i in range(9): c=r.randint(40,230,3); m.rect(.2+i*.32,.75+.12*(i%2),.48+i*.32,1.95,-.12,c,0,.95); m.rect(.31+i*.32,1.95,.37+i*.32,2.2,-.12,c*.7)
    m.rect(.1,0,3.1,.6,-.1,(112,96,86))
L.append(shop((190,180,170),(130,116,98),cloth,(120,30,90)))
def pharm(m): m.rect(.1,0,3.1,2.3,-.3,(196,206,206),0,.7); kirana(m); m.rect(.15,0,3.05,.95,-.02,(206,226,226),0,.15); m.rect(.2,.15,3.0,.85,0,(150,176,182),0,.1)
L.append(shop((220,224,222),(200,206,204),pharm,(20,130,80)))
def food(m): m.rect(.1,1.2,3.1,2.3,-.45,(150,126,92)); m.rect(.15,0,3.05,.9,0,(176,178,180),0,.25); m.rect(.3,.9,.9,1.15,-.05,(60,58,56),0,.4); m.rect(1.1,.9,1.9,1.05,-.05,(206,140,56)); m.rect(2.0,.9,2.9,1.2,-.05,(130,146,150),0,.15); m.rect(.6,1.5,2.6,2.1,-.44,(190,50,34))
L.append(shop((210,200,180),(120,100,76),food,(210,120,20)))
def bank(m): m.rect(.1,0,3.1,2.3,-.12,(40,52,60),0,.05); [m.rect(u,0,u+.05,2.3,-.06,(180,184,186),0,.3) for u in(.1,1.1,1.6,2.1,3.05)]; m.rect(1.45,.95,1.5,1.35,-.02,(220,220,220),0,.2)
L.append(shop((206,204,200),(40,52,60),bank,(24,60,130)))
m=M((150,146,140)); m.rect(.3,0,2.9,2.6,-.6,(44,42,40),0,.95); m.ao[(U>.3)&(U<2.9)&(Vv<2.6)]*=np.clip(1.1-Vv/3,.3,1)[(U>.3)&(U<2.9)&(Vv<2.6)]; L.append(m)
m=M((190,178,160)); m.rect(.9,0,2.3,2.2,-.15,(82,54,36),0,.6); m.rect(1.58,0,1.62,2.2,-.18,(40,28,20)); m.rect(.6,2.35,2.6,2.45,.4,(186,180,170),.8); m.shade(.6,2.6,2.35,.9,.6); m.rect(.75,0,2.45,.15,.25,(150,146,140)); L.append(m)
A,B=zip(*[m.out() for m in L]); print('facade layers',len(L))
def sv(a,n,q=92): Image.fromarray(np.concatenate(a)).save(OUT+n,'WEBP',quality=q,method=4,exact=True)
# rgb and alpha stored separately to avoid premultiply loss
sv([a[...,:3] for a in A],'fa.webp'); sv([np.dstack([a[...,3],b[...,3],b[...,2]]) for a,b in zip(A,B)],'fm.webp'); sv([np.dstack([b[...,0],b[...,1],b[...,2]*0+255]) for b in B],'fn.webp',95)
Image.fromarray(np.concatenate([np.concatenate([A[i][...,:3]*(B[i][...,2:3]/255.) for i in range(k,k+8)],1) for k in(0,8,16)]).astype(np.uint8)).resize((1600,600)).save('work/fac.png')
# ground materials (tileable): 0 asphalt 1 paver 2 dirt 3 grass 4 concrete roof 5 ballast 6 sand 7 corrugated 8 forest floor 9 rock
G=[]
def gm(c,h,r): 
    gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,1,0)-np.roll(h,-1,0); n=np.stack([-gx,-gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    G.append((c.clip(0,255).astype(np.uint8),np.dstack([n[...,0]*127+128,n[...,1]*127+128,r*255]).clip(0,255).astype(np.uint8)))
g3=lambda c,v:np.array(c,np.float32)*v[...,None]
sp=nd.gaussian_filter(np.random.RandomState(1).rand(N,N),.9,mode='wrap'); sp=(sp-sp.mean())/sp.std(); big=noise(4,5,31)
cr=np.abs(noise(5,4,41)-.5); crack=np.exp(-(cr/.004)**2)*(noise(3,2,44)>.52); pa=(noise(3,3,51)>.62)
gm(g3((92,91,90),(.86+.28*big)*(1+.13*sp)*(1-.45*crack)*(1-.12*pa)),sp*.32-crack*1.2,np.clip(.86-.05*sp,0,1))
u=xx/N*4;v=yy/N*4; e=np.minimum(np.minimum(u%1,1-u%1),np.minimum(v%.5,.5-v%.5)); r=np.random.RandomState(3).rand(8,4)[(v*2).astype(int)%8,u.astype(int)%4]; q=e<.022; col=np.where((((v*2).astype(int)+u.astype(int))%2==0)[...,None],g3((158,120,100),.86+.25*r),g3((150,146,138),.86+.25*r)); gm(col*(.8+.4*big[...,None])*(1+.06*sp[...,None])*np.where(q,.6,1)[...,None],np.where(q,-1.2,0)+sp*.12,np.full((N,N),.85))
gm(g3((142,122,98),(.72+.5*noise(5,6,61))*(1+.09*sp)),noise(20,5,62)*9+sp*.4,np.full((N,N),.96))
bl=nd.gaussian_filter(np.random.RandomState(6).rand(N,N),(2.2,.6),mode='wrap'); bl=(bl-bl.mean())/bl.std(); t=noise(6,4,71); gm((np.array((84,100,48))*(1-t[...,None])+np.array((128,120,70))*t[...,None])*(1+.24*bl[...,None]),bl*1.1,np.full((N,N),.95))
st=noise(3,5,81); gm(g3((148,145,138),(.70+.55*st)*(1+.05*sp)),sp*.12+noise(30,3,82)*2,np.full((N,N),.92))
P=np.random.RandomState(9).rand(1100,2)*N; from scipy.spatial import cKDTree; T=cKDTree(P,boxsize=N); d,i=T.query(np.stack([xx+.5,yy+.5],-1)%N,k=2); w=d[...,1]-d[...,0]; rr=np.random.RandomState(2).rand(1100)[i[...,0]]; gm(g3((124,112,102),(.5+.75*rr)*np.clip(w/5,.25,1)),np.clip(w,0,7)*1.1,np.full((N,N),.93))
gm(g3((198,176,138),(.85+.25*noise(8,5,91))*(1+.05*sp)),noise(14,4,92)*8+sp*.3,np.full((N,N),.97))
co=np.sin(xx/N*2*np.pi*24); gm(g3((150,154,158),(.75+.4*noise(4,5,95))),co*1.3,np.full((N,N),.55))
lf=nd.gaussian_filter(np.random.RandomState(16).rand(N,N),1.6,mode='wrap'); lf=(lf-lf.mean())/lf.std(); gm((np.array((74,72,44))+lf[...,None]*np.array((26,20,10)))*(.7+.6*noise(6,4,97))[...,None],lf*1.4,np.full((N,N),.95))
rk=noise(6,6,98); gm(g3((120,112,102),.55+.85*rk),rk*26,np.full((N,N),.9))
sv([a for a,b in G],'ga.webp'); sv([b for a,b in G],'gn.webp',95)
Image.fromarray(np.concatenate([np.concatenate([G[i][0] for i in range(k,k+5)],1) for k in(0,5)])).resize((1500,600)).save('work/gnd.png')
# tileable noise RGBA for shaders
Image.fromarray(np.dstack([(noise(4,6,s)-.5)*1.9*127+128 for s in(101,102,103)]).clip(0,255).astype(np.uint8)).save(OUT+'noise.png')
