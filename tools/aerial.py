from common import *
import pickle, shapely
from PIL import Image,ImageDraw
from scipy import ndimage as nd
s=4096*2/(NX*C); w,h=int(NX*C*s),int(NZ*C*s); print(w,h)
B=pickle.load(open('work/bld.pkl','rb')); R=pickle.load(open('work/roads.pkl','rb')); rs=np.random.RandomState(3)
lc=np.asarray(Image.fromarray(np.load('work/lc.npy')).resize((w,h),0)); wa=nd.zoom
sd=np.asarray(Image.fromarray(np.load('work/sdf.npy').astype(np.float32)).resize((w,h),1)); E=np.asarray(Image.fromarray(np.load('work/elev.npy')).resize((w,h),1))
pal=np.array([[118,110,94],[92,104,62],[58,78,42],[62,76,50],[178,160,128],[108,112,72],[116,116,78],[132,126,116],[142,126,106]],np.float32)
def noise(o): return np.asarray(Image.fromarray(rs.rand(h//o+2,w//o+2).astype(np.float32)).resize((w,h),2))-.5
N=noise(3)*.5+noise(12)*.6+noise(50)*.6
im=pal[lc]; im=np.stack([nd.gaussian_filter(im[...,k],1) for k in range(3)],-1); steep=np.clip((E-30)/60,0,1)[...,None]*(np.isin(lc,[0,6]))[...,None]; im=im*(1-steep*.8)+np.array([84,94,58])*steep*.8
im*=(1+N*.22)[...,None]; gy,gx=np.gradient(nd.gaussian_filter(E,2)); im*=np.clip(1+(gx*.9+gy*.5)*.16,.6,1.35)[...,None]
I=Image.fromarray(im.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(I); xf=lambda c:[((x-X0)*s,(z-Z0)*s) for x,z in c]
for k,wd,sw,fl,*_,p,hh in sorted(R,key=lambda r:-r[0]):
    d.line(xf(p),fill=(98,94,90) if k<20 else (92,80,72),width=max(1,int(round((wd+sw)*s*(1.25 if k<5 else 1)))))
ro=np.array([[134,128,122],[158,142,124],[168,160,148],[176,170,160],[120,132,142],[140,146,150],[150,122,98]]); sl=np.array([[122,124,130],[104,120,142],[150,112,88],[138,134,128]])
co=[shapely.get_coordinates(q) for q in B['g']]
sh=Image.new('L',(w,h),0); ds=ImageDraw.Draw(sh)
for c,H in zip(co,B['h']):
    if H>7: ds.polygon(xf(np.concatenate([c[:-1],(c+[H*.55,-H*.35])[:-1]]) if False else c+[H*.5,-H*.32]),fill=150); 
a=np.asarray(sh).astype(np.float32)/255; J=np.asarray(I).astype(np.float32)*(1-a*.62)[...,None]; I=Image.fromarray(J.astype(np.uint8)); d=ImageDraw.Draw(I)
v=rs.randint(-20,20,(len(co),1))+rs.randint(-6,6,(len(co),3)); pick=rs.randint(0,4,len(co))
for c,S,q,k in zip(co,B['st'],v,pick): d.polygon(xf(c),fill=tuple(int(x) for x in ((sl[k] if S==0 else ro[S])+q).clip(0,255)))
im=np.asarray(I).astype(np.float32); t=np.clip(sd/6+.5,0,1)[...,None]; dp=np.clip(-sd/55,0,1)[...,None]; wc=np.array([112,114,98])*(1-dp)+np.array([66,88,94])*dp; im=im*t+wc*(1+N*.05)[...,None]*(1-t)
Image.fromarray(im.clip(0,255).astype(np.uint8)).save('work/aerial.png'); I=Image.open('work/aerial.png'); I.resize((4096,int(4096*h/w)),3).save('game/tex/aerial.jpg',quality=86); I.resize((8192,h)) if 0 else None
I.resize((900,int(900*h/w)),3).save('work/aer_s.png'); I.crop((1300,8000,2300,8800)).save('work/aer_c.png')
