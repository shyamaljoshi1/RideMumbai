import numpy as np
from PIL import Image
from scipy import ndimage as nd
rng=np.random.default_rng(4);S=1024
def cut(t,clean=0):
    im=np.asarray(Image.open(f'dl/tx/i/T_{t}_diff.png').convert('RGB')).astype(np.float32);a=np.asarray(Image.open(f'dl/tx/i/T_{t}_alpha.png').convert('RGB'))[...,0]
    m=a>120;m&=~((im.min(-1)>200));m=nd.binary_opening(m,iterations=clean) if clean else m;l,n=nd.label(nd.binary_dilation(m,iterations=3));out=[]
    for i,s in enumerate(nd.find_objects(l)):
        h,w=s[0].stop-s[0].start,s[1].stop-s[1].start
        if h*w<9000: continue
        al=(a[s]*((l[s]==i+1)&m[s])).astype(np.uint8);out.append(Image.fromarray(np.dstack([im[s].clip(0,255).astype(np.uint8),al]),'RGBA'))
    print(t,len(out),[o.size for o in out]);return out
def compose(cuts,n,size,col,tilt=1.):
    o=np.zeros((S,S,3),np.float32)+np.array(col)*40;A=np.zeros((S,S),np.float32)
    lob=[(rng.uniform(.28,.72)*S,rng.uniform(.28,.72)*S,rng.uniform(.13,.26)*S) for _ in range(7)]
    for k in range(n):
        q=k/n;c=cuts[rng.integers(len(cuts))];sz=size*rng.uniform(.7,1.25);r=sz/max(c.size);im=c.resize((max(4,int(c.width*r*rng.uniform(.55,1))),max(4,int(c.height*r))),1).rotate(rng.uniform(0,360),expand=True,resample=3)
        x0,y0,R=lob[rng.integers(7)];th=rng.uniform(0,6.28);d=R*np.sqrt(rng.uniform());x=int(x0+np.cos(th)*d-im.width/2);y=int(y0+np.sin(th)*d-im.height/2)
        if x<8 or y<8 or x+im.width>S-8 or y+im.height>S-8: continue
        b=np.asarray(im).astype(np.float32);a=b[...,3:]/255;light=(.34+.80*q**1.3)*rng.uniform(.8,1.15);warm=rng.uniform(-.06,.10)
        c3=b[...,:3]*light*np.array(col)*np.array([1+warm,1,1-warm]);sl=(slice(y,y+im.height),slice(x,x+im.width));o[sl]=o[sl]*(1-a)+c3*a;A[sl]=np.maximum(A[sl],a[...,0])
    print('cover',(A>.4).mean());idx=nd.distance_transform_edt(A<.5,return_distances=False,return_indices=True);o2=o[idx[0],idx[1]];o=np.where(A[...,None]<.5,o2,o)
    return np.dstack([o.clip(0,255),A*255]).astype(np.uint8)
j=cut('jacaranda_tree_leaves');i=cut('island_tree_01_leaves',4);t=cut('pachira_aquatica_01_leaves')
t=[q for q in t if q.width<520]
c0=compose(j,150,260,(1.0,1.02,.72));c1=compose(i,620,105,(.92,1.0,.80))
old=Image.open('work/leaf_old.webp').convert('RGBA');w=old.width//3;p=np.asarray(old.crop((2*w,0,3*w,old.height)).resize((S,S),1)).astype(np.float32);g=p[...,:3].mean(-1,keepdims=True);p[...,:3]=g+(p[...,:3]-g)*.75
o=np.concatenate([c0,c1,p.astype(np.uint8)],1);Image.fromarray(o).save('game/tex/leaf.webp',quality=84,method=5,exact=True)
z=Image.new('RGB',(1500,500),(150,170,190));q=Image.fromarray(o).resize((1500,500));z.paste(q,(0,0),q);z.save('work/lf.png')
