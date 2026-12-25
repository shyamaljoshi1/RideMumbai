# atlas + card geometry + pack. stage 1 writes the mango crown for its far picture, stage 2 packs
import sys,json,gzip,numpy as np
from PIL import Image
from scipy import ndimage as nd
rng=np.random.default_rng(5);stage=int(sys.argv[1]);S=512;R='work/tr/'
def tile(n,sz=(S,S),gain=1.,alpha=1.):
    c=np.asarray(Image.open(R+n+'_a.png')).astype(np.float32)/255;m=np.asarray(Image.open(R+n+'_n.png')).astype(np.float32)/255;k=c.shape[0]//sz[1];f=lambda x:x.reshape(sz[1],k,sz[0],k,-1).mean((1,3));a=f(c[...,3:]);C=f((c[...,:3]**2.2)*c[...,3:])/np.maximum(a,1e-4);N=f(m[...,:3]*c[...,3:])/np.maximum(a,1e-4)
    ix=nd.distance_transform_edt(a[...,0]<.12,return_distances=False,return_indices=True);C=C[ix[0],ix[1]]*gain;N=N[ix[0],ix[1]];N=N*2-1;N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-5
    return np.dstack([C.clip(0,1)**(1/2.2),np.clip(a*alpha,0,1)]),N*.5+.5
A=np.zeros((S*4,S*4,4),np.float32);A[...,:3]=.25;NM=np.full((S*4,S*4,3),.5,np.float32);NM[...,2]=1
def put(n,cx,cy,**k): a,m=tile(n,**k);A[cy*S:cy*S+S,cx*S:cx*S+S]=a;NM[cy*S:cy*S+S,cx*S:cx*S+S]=m
for i in range(4): put(f'jac_c{i}',i,0,gain=1.85,alpha=1.15);put(f'isl_c{i}',i,1,gain=1.5,alpha=1.1)
old=Image.open('work/bak2/tex/leaf.webp').convert('RGBA');fr=np.asarray(old.crop((2048,0,3072,1024)).resize((S,S*2),1)).astype(np.float32)/255;A[2*S:,:S]=fr
J=json.load(open(R+'jac.json'));jc=np.array(J['cards']);jc=jc[jc[:,1]>4.9]
def cards(c,row,size,xz=1.,extra=0,y=1.):
    P=[];N=[];U=[];F=[]
    if extra: e=c[rng.integers(len(c),size=extra)].copy();e[:,:3]+=rng.normal(0,.55,(extra,3));e[:,3:6]*=.9;c=np.r_[c,e]
    for x in c:
        p=x[:3]*[xz,y,xz];cn=x[3:6];s=size(x[6]);t=int(rng.integers(4));th=rng.uniform(0,6.28)
        for q in (0,1):
            a=th+q*1.571+rng.normal(0,.15);tl=rng.normal(0,.22);r=np.array([np.cos(a),0,np.sin(a)]);u=np.array([-np.sin(a)*np.sin(tl),np.cos(tl),np.cos(a)*np.sin(tl)]);b=len(P);fl=rng.integers(2)*2-1
            for X,Y in((-1,-1),(1,-1),(1,1),(-1,1)): P.append(p+r*X*s+u*Y*s);N.append(cn);U.append([(t+.5+X*fl*.488)/4,(row+.5-Y*.488)/4])
            F+=[[b,b+1,b+2],[b,b+2,b+3]]
    return [np.array(v,np.float32) for v in(P,N,U)]+[np.array(F,np.uint32)]
def raw(n):
    d=json.load(open(R+n+'.json'));b=np.fromfile(R+n+'.bin',np.uint8);v=b[:d['nv']*32].view(np.float32);n_=d['nv'];return [v[:n_*3].reshape(-1,3).copy(),v[n_*3:n_*6].reshape(-1,3).copy(),v[n_*6:].reshape(-1,2).copy(),b[n_*32:].view(np.uint32).reshape(-1,3).copy()]
def join(ms):
    o=0;F=[]
    for m in ms: F.append(m[3]+o);o+=len(m[0])
    return [np.concatenate([m[i] for m in ms]) for i in range(3)]+[np.concatenate(F)]
def bark(xz=1.,y=1.):
    t=raw('jac_trunk_s');b=raw('jac_bough_s');t[2]=np.stack([np.clip(t[2][:,0]%1.0001,.002,.998)*.5,t[2][:,1]%1.0001],1);b[2]=np.stack([.5+np.clip(b[2][:,0]%1.0001,.004,.996)*.5,b[2][:,1]],1);m=join([t,b]);m[0]*=np.array([xz,y,xz],np.float32);return m
kj=cards(jc,0,lambda h:h*1.12);MX,MY=.66,.80;km=cards(jc,1,lambda h:max(.62,h*1.0),MX,170,MY);bj,bm=bark(),bark(MX,MY)
if stage==1:
    Image.fromarray((A*255).round().astype(np.uint8)).save(R+'tx/mng_1.png');Image.open(R+'tx/jac_2.png').save(R+'tx/mng_2.png');Image.open(R+'tx/jac_0.png').save(R+'tx/mng_0.png')
    t=raw('jac_trunk');t[0]*=np.array([MX,MY,MX],np.float32);b=raw('jac_bough_s');b[0]*=np.array([MX,MY,MX],np.float32);m=join([km,t,b]);n=[len(km[0]),len(t[0]),len(b[0])];ex=np.array(J['ex'])*[MX,MY,MX];ct=np.array(J['ctr'])*[MX,MY,MX];h=max(np.abs(m[0][:,[0,2]]).max(),m[0][:,1].max()/2)*1.02;ao=np.linalg.norm((m[0]-ct)/ex,axis=1).astype(np.float32);mt=np.repeat([1,2,0],n).astype(np.float32)
    for j,an in enumerate((.3,.3+np.pi/2)):
        open(R+f'mng_i{j}.bin','wb').write(b''.join(x.astype(np.float32).tobytes() for x in(m[0],m[1],m[2],ao,mt))+m[3].astype(np.uint32).tobytes());json.dump(dict(nv=len(m[0]),nf=len(m[3]),c=[0,float(h),0],dir=[float(np.cos(an)),0,float(np.sin(an))],h=float(h)),open(R+f'mng_i{j}.json','w'))
    print('mango',h);sys.exit()
put('jac_i0',1,2,gain=1.85,alpha=1.25);put('jac_i1',2,2,gain=1.85,alpha=1.25);put('mng_i0',1,3,gain=1.1,alpha=1.25);put('mng_i1',2,3,gain=1.1,alpha=1.25)
def far(h,row,ctr,ex):
    P=[];N=[];U=[];F=[]
    for k,an in enumerate((.3,.3+np.pi/2)):
        D=np.array([np.cos(an),0,np.sin(an)]);r=np.cross([0,1,0],D);b=len(P)
        for X,Y in((-1,0),(1,0),(1,1),(0,1),(-1,1),(0,0)):
            p=r*X*h+np.array([0,Y*2*h,0]);cn=(p-ctr)/ex;cn=cn+D*0;P.append(p);N.append(cn/max(np.linalg.norm(cn),1.));U.append([(1+k+.5+X*.498)/4,(row+1-.002-Y*.996)/4])
        F+=[[b,b+5,b+3],[b,b+3,b+4],[b+5,b+1,b+2],[b+5,b+2,b+3]]
    return [np.array(v,np.float32) for v in(P,N,U)]+[np.array(F,np.uint32)]
hm=json.load(open(R+'mng_i0.json'))['h'];ct,ex=np.array(J['ctr']),np.array(J['ex']);s=np.array([MX,MY,MX]);G=dict(leaf0=kj,bark0=bj,far0=far(J['h'],2,ct,ex),leaf1=km,bark1=bm,far1=far(hm,3,ct*s,ex*s))
H={};B=b''
for k,(P,N,U,F) in G.items():
    H[k]=[len(P),F.size,len(B)];n=np.zeros((len(P),4),np.int8);nl=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1.) if 'bark' not in k else N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-5);n[:,:3]=np.round(nl*127);B+=P.tobytes()+U.tobytes()+n.tobytes()+F.astype(np.uint16).tobytes();B+=b'\0'*(-len(B)%4);print(k,len(P),len(F),P.min(0).round(1),P.max(0).round(1),len(P)<65536)
h=json.dumps(H).encode();h+=b' '*(-len(h)%4);O='game/';open(O+'models/trees.bin','wb').write(gzip.compress(len(h).to_bytes(4,'little')+h+B,9))
Image.fromarray((A*255).round().astype(np.uint8)).save(O+'tex/leaf.webp',quality=86,method=5,exact=True);Image.fromarray((NM*255).round().astype(np.uint8)).save(O+'tex/leafn.webp',quality=80,method=5)
b=Image.new('RGB',(1024,512));b.paste(Image.open(R+'tx/jac_2.png').convert('RGB').resize((512,512),1),(0,0));b.paste(Image.open(R+'tx/jac_0.png').convert('RGB').resize((512,512),1),(512,0));b.save(O+'tex/bark.webp',quality=82,method=5)
