import numpy as np
from PIL import Image,ImageDraw,ImageFilter
rs=np.random.RandomState(4);S=1024
def leaf(d,x,y,a,l,w,c):
    t=np.linspace(0,1,9);p=[]
    for s in(1,-1):
        for k in(t if s>0 else t[::-1]): r=w*np.sin(np.pi*k**.8)*s; p.append((x+np.cos(a)*k*l-np.sin(a)*r,y+np.sin(a)*k*l+np.cos(a)*r))
    d.polygon(p,fill=c+(255,)); d.line([(x,y),(x+np.cos(a)*l*.9,y+np.sin(a)*l*.9)],fill=tuple(int(v*1.25) for v in c)+(255,),width=1)
def cluster(kind):
    im=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(im)
    if kind==2: # coconut frond, vertical
        d.line([(S/2,S),(S/2,10)],fill=(120,122,70,255),width=9)
        for i in range(150):
            y=S-20-i*6.5; 
            for s in(-1,1): L=430*np.sin(np.pi*min(1,(i+14)/165))**.7*rs.uniform(.85,1.05); a=(-np.pi/2+s*rs.uniform(.75,1.05)); v=rs.uniform(.7,1.15); leaf(d,S/2,y,a,L,7,tuple(int(q*v) for q in(92,112,50)))
        return im
    n=1500 if kind==0 else 1700
    for i in range(n):
        r=S*.44*np.sqrt(rs.rand())*(.8+.2*rs.rand()); t=rs.rand()*6.283; x,y=S/2+r*np.cos(t),S/2+r*np.sin(t); dp=i/n; v=(.42+.75*dp)*rs.uniform(.82,1.18)
        base=(80,108,42) if kind==0 else (66,96,44); 
        if kind==1 and rs.rand()<0: base=(190,60,30)
        leaf(d,x,y,rs.rand()*6.283,rs.uniform(38,66) if kind==0 else rs.uniform(26,44),rs.uniform(7,11) if kind==0 else rs.uniform(6,9),tuple(int(min(255,q*v)) for q in base))
    return im
ims=[cluster(k).resize((512,512),3) for k in range(3)]
o=Image.new('RGBA',(1536,512))
for i,m in enumerate(ims):
    a=np.asarray(m).astype(np.float32); rgb=a[...,:3]; al=a[...,3:]; b=Image.fromarray(a.astype(np.uint8)); f=np.asarray(b.filter(ImageFilter.GaussianBlur(9))).astype(np.float32); mean=(rgb*al).sum((0,1))/al.sum(); rgb=np.where(al>8,rgb,mean); o.paste(Image.fromarray(np.dstack([rgb,al]).astype(np.uint8)),(i*512,0))
o.save('game/tex/leaf.webp',quality=90,exact=True)
