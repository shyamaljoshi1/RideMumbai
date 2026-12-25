import sys,json,gzip,subprocess,numpy as np;sys.path.insert(0,'tools')
from gl import load
from PIL import Image
G='dl/gz/';W,H=2048,3072
def obj(fn):
    V=[];U=[];N=[];g={};m=''
    for l in open(fn):
        a=l.split()
        if not a: continue
        if a[0]=='v':V.append(a[1:4])
        elif a[0]=='vt':U.append(a[1:3])
        elif a[0]=='vn':N.append(a[1:4])
        elif a[0]=='usemtl':m=a[1]
        elif a[0]=='f':
            q=[tuple(map(int,x.split('/'))) for x in a[1:]]
            for i in range(1,len(q)-1): g.setdefault(m,[]).extend((q[0],q[i],q[i+1]))
    V,U,N=(np.array(x,np.float32) for x in(V,U,N));o={}
    for k,f in g.items():
        f=np.array(f)-1;P=V[f[:,0]];n=N[f[:,2]];o[k]=(np.stack([-P[:,0],P[:,2],-P[:,1]],1),np.stack([-n[:,0],n[:,2],-n[:,1]],1),U[f[:,1]])   # mirrored: right-hand drive
    return o
def uvm(u,x,y,w,h):  # tile in px, image v up
    u=u-np.floor(u*.99999+1e-7);return np.stack([(x+u[:,0]*w)/W,(y+(1-u[:,1])*h)/H],1)
def car(fn,body,wheel,tile,wt,L,kind,sc=(1,1,1)):
    o=obj(G+fn);P,N,U=o[body];Q,M,X=o[wheel];s=L/np.ptp(P[:,2]);c=np.array([(P[:,0].min()+P[:,0].max())/2,Q[:,1].min(),(P[:,2].min()+P[:,2].max())/2]);sc=np.array(sc,np.float32);A=[]
    for p,n,u,t,k in ((P,N,U,tile,kind),(Q,M,X,wt,4))+(((o['Windows'][0],o['Windows'][1],o['Windows'][2]*0+.5,tile,5),) if 'Windows' in o else ()): A.append(((p-c)*s*sc,n,uvm(u,*t),np.full(len(p),k)))
    r=[np.concatenate([a[i] for a in A]) for i in range(4)];F=np.arange(len(r[0])).reshape(-1,3)[:,::-1];print(fn,len(F),r[0].min(0).round(2),r[0].max(0).round(2));return r+[F]
def weld(m):
    P,N,U,K,F=m;a=np.concatenate([P.round(4),N.round(2),U.round(5),K[:,None]],1);_,i,v=np.unique(a,axis=0,return_index=True,return_inverse=True);return [P[i],N[i],U[i],K[i],v.ravel()[F]]
out=dict(hatch=weld(car('hatchback/meshes/hatchback.obj','Hatchback','Wheels3',(0,0,1024,1024),(1024,1024,512,512),3.85,0)),sedan=weld(car('prius_hybrid/meshes/Hybrid.obj','Hybrid','Wheels3',(1024,0,1024,1024),(1024,1024,512,512),4.4,1,(.94,.98,1))),suv=weld(car('hatchback/meshes/hatchback.obj','Hatchback','Wheels3',(0,0,1024,1024),(1024,1024,512,512),4.25,0,(.98,1.10,1))),bus=weld(car('bus/meshes/bus.obj','Bus','Wheels_01',(0,1024,1024,1024),(1536,1024,512,512),10.8,2,(1.04,.97,1))))
T={'cover':('covered_car',(0,2048,1024,1024),4600),'ubox':('utility_box_02',(1024,2048,512,512),900),'bags':('trashbag',(1536,2048,512,512),700),'crate':('plastic_crate_02',(1024,2560,512,512),1100),'drum':('barrel_03',(1536,2560,512,512),700),'wood':('wooden_crate_02',(1536,1536,512,512),700),'tyre':('old_tyre',(1024,1536,512,512),600)}
job=[]
for k,(n,t,f) in T.items():
    L=load(n);o=0;P=[];N=[];U=[];F=[]
    for p in L:
        if 'lid' in p['node']: continue
        P.append(p['P']);N.append(p['N']);U.append(p['UV']);F.append(p['F']+o);o+=len(p['P'])
    P,N,U,F=map(np.concatenate,(P,N,U,F));P[:,1]-=P[:,1].min();V=np.concatenate([P,N,U],1).astype(np.float32);open(f'work/car/{k}.bin','wb').write(V.tobytes()+F.astype(np.uint32).tobytes());json.dump(dict(nv=len(P),nf=len(F)),open(f'work/car/{k}.json','w'));job.append(f'{k}:{f}');out[k]=(P,N,U,t)
print(subprocess.run(['node','simp2.mjs']+job,cwd='npm',capture_output=True,text=True).stdout)
for k,(n,t,f) in T.items():
    P,N,U,t=out[k];F=np.fromfile(f'work/car/{k}_i.bin',np.uint32).reshape(-1,3);i,v=np.unique(F,return_inverse=True);u=U[i];u=u-np.floor(u*.99999+1e-7);out[k]=[P[i],N[i],np.stack([(t[0]+u[:,0]*t[2])/W,(t[1]+u[:,1]*t[3])/H],1),np.full(len(i),3),v.reshape(-1,3)]
Hd={};B=b''
for k,(P,N,U,K,F) in out.items():
    Hd[k]=[len(P),F.size,len(B)];n=np.zeros((len(P),4),np.int8);n[:,:3]=np.round(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6)*127);n[:,3]=K;B+=P.astype(np.float32).tobytes()+U.astype(np.float32).tobytes()+n.tobytes()+F.astype(np.uint16).tobytes();B+=b'\0'*(-len(B)%4)
h=json.dumps(Hd).encode();h+=b' '*(-len(h)%4);O='game/';open(O+'models/cars.bin','wb').write(gzip.compress(len(h).to_bytes(4,'little')+h+B,9))
A=np.zeros((H,W,4),np.uint8)
def put(f,t,mask=None):
    im=Image.open(f).convert('RGBA').resize((t[2],t[3]),1) if Image.open(f).mode!='RGBA' else None
    if im is None: q=Image.open(f);im=Image.merge('RGBA',[c.resize((t[2],t[3]),1) for c in q.split()])
    a=np.asarray(im).copy()
    if mask is not None: a[...,3]=mask
    A[t[1]:t[1]+t[3],t[0]:t[0]+t[2]]=a
put(G+'hatchback/materials/textures/hatchback.png',(0,0,1024,1024));put(G+'prius_hybrid/materials/textures/Hybrid.png',(1024,0,1024,1024));put(G+'bus/materials/textures/bus.png',(0,1024,1024,1024));put(G+'hatchback/materials/textures/wheels3.png',(1024,1024,512,512),255);put(G+'suv/materials/textures/wheels_01.png',(1536,1024,512,512),255)
import glob
for k,(n,t,f) in T.items(): put(glob.glob(f'dl/ph/{n}/textures/*diff*')[0],t,255)
Image.fromarray(A).save(O+'tex/cars.webp',quality=84,method=5,exact=True);Image.fromarray(A).convert('RGB').resize((1024,1536)).save('work/mm.png')
