import numpy as np, struct, json
from skimage import measure
import fast_simplification as fs
V=lambda *a:np.array(a,float)
ln=lambda v:np.sqrt((v*v).sum(-1))
def sph(c,r): c=V(*c); return lambda p:ln(p-c)-r
def ell(c,r):
    c=V(*c);r=V(*r)
    def f(p): q=(p-c)/r;k=ln(q);k2=ln(q/r);return k*(k-1)/np.maximum(k2,1e-6)
    return f
def cap(a,b,r,r2=None):
    a=V(*a);b=V(*b);r2=r if r2 is None else r2;ba=b-a;L=(ba*ba).sum()+1e-12
    def f(p): h=np.clip(((p-a)@ba)/L,0,1);return ln(p-a-h[...,None]*ba)-(r+(r2-r)*h)
    return f
def box(c,h,r=.02,rot=None):
    c=V(*c);h=V(*h)-r
    def f(p):
        q=p-c
        if rot is not None: q=q@rot
        q=np.abs(q)-h;return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
    return f
def cyl(a,b,r,rd=.01):
    a=V(*a);b=V(*b);L=np.linalg.norm(b-a);d=(b-a)/L
    def f(p):
        q=p-a;t=q@d;rr=ln(q-t[...,None]*d)-r+rd;h=np.abs(t-L/2)-L/2+rd
        return np.minimum(np.maximum(rr,h),0)+np.sqrt(np.maximum(rr,0)**2+np.maximum(h,0)**2)-rd
    return f
def tor(c,ax,R,r):
    c=V(*c);d=V(*ax);d=d/np.linalg.norm(d)
    def f(p): q=p-c;t=q@d;rr=ln(q-t[...,None]*d)-R;return np.sqrt(rr*rr+t*t)-r
    return f
def poly2(P):
    P=np.array(P,float)
    def f(u,v):
        d=np.full(u.shape,1e9);s=np.ones(u.shape)
        for i in range(len(P)):
            a,b=P[i],P[i-1];ex,ey=b-a;wx,wy=u-a[0],v-a[1];h=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey),0,1)
            d=np.minimum(d,(wx-ex*h)**2+(wy-ey*h)**2)
            c1=v>=a[1];c2=v<b[1];c3=ex*wy>ey*wx;s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
        return s*np.sqrt(d)
    return f
def side(P): g=poly2(P);return lambda p:g(p[...,2],p[...,1])      # (z,y)
def top(P): g=poly2(P+[(-x,z) for x,z in P[::-1]]);return lambda p:g(p[...,0],p[...,2])   # half outline (x,z)
def front(P): g=poly2(P+[(-x,y) for x,y in P[::-1]]);return lambda p:g(p[...,0],p[...,1])
def smax(k,*F):
    def f(p):
        d=F[0](p)
        for g in F[1:]: e=g(p);h=np.clip(.5-.5*(e-d)/k,0,1);d=e*(1-h)+d*h+k*h*(1-h)
        return d
    return f
def smin(k,*F):
    def f(p):
        d=F[0](p)
        for g in F[1:]: e=g(p);h=np.clip(.5+.5*(e-d)/k,0,1);d=e*(1-h)+d*h-k*h*(1-h)
        return d
    return f
def off(f,o): return lambda p:f(p)+o
def neg(f): return lambda p:-f(p)
def inter(*F): return lambda p:np.max([f(p) for f in F],0)
def uni(*F): return lambda p:np.min([f(p) for f in F],0)
def sub(a,*B): return inter(a,*[neg(b) for b in B])
def mir(f): return lambda p:f(np.stack([np.abs(p[...,0]),p[...,1],p[...,2]],-1))
def rx(a): c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]]).T
def ry(a): c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]]).T
def rz(a): c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]]).T
MAT=dict(matte=0,paint=1,glass=2,metal=3,rubber=4,head=5,tail=6,skin=7,cloth=8,tint=9,tint2=10)
class Group:
    def __init__(s,k=0): s.k=k;s.p=[]
    def add(s,f,col,mat='matte'): s.p.append((f,col,MAT[mat]));return s
    def ev(s,p):
        d=None
        for f,_,_ in s.p:
            e=f(p)
            if d is None: d=e
            elif s.k>0: h=np.clip(.5+.5*(e-d)/s.k,0,1);d=e*(1-h)+d*h-s.k*h*(1-h)
            else: d=np.minimum(d,e)
        return d
def bake(name,groups,lo,hi,res,faces,far=0):
    lo=V(*lo);hi=V(*hi);n=np.ceil((hi-lo)/res).astype(int)+1
    ax=[lo[i]+np.arange(n[i])*res for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32)
    full=lambda p:np.min([g.ev(p) for g in groups],0)
    vs=[];fsx=[];out=[];o=0;grids=[g.ev(G) for g in groups]
    ms=[]
    for g,D in zip(groups,grids):
        if D.min()>=0: continue
        D=np.pad(D,1,constant_values=.5);v,f,_,_=measure.marching_cubes(D,0);v=(v-1)*res+lo;ms.append((g,v,f[:,::-1]))
    tot=sum(len(f) for _,_,f in ms)
    res_=[]
    for target in ([faces,far] if far else [faces]):
        o=0;P=[];F=[];N=[];C=[];A=[]
        for g,v,f in ms:
            t=max(60 if target==faces else 24,int(target*(len(f)/tot)**.8/sum((len(x[2])/tot)**.8 for x in ms)))
            if len(f)>t: v2,f2=fs.simplify(v.astype(np.float32),f.astype(np.int64),1-t/len(f),agg=3)
            else: v2,f2=v,f
            if target!=faces and len(f2)>1.25*t:
                cs=res*2
                for _ in range(14):
                    kk=np.floor(v/cs).astype(int);_,iv,cn=np.unique(kk,axis=0,return_inverse=True,return_counts=True);iv=iv.ravel()
                    c2=np.stack([np.bincount(iv,v[:,a]) for a in range(3)],1)/cn[:,None];ff=iv[f];ff=ff[(ff[:,0]!=ff[:,1])&(ff[:,1]!=ff[:,2])&(ff[:,0]!=ff[:,2])];ff=np.unique(ff,axis=0)
                    if len(ff)<=1.2*t: break
                    cs*=1.18
                if len(ff)>3: v2,f2=c2,ff
            e=res*.8
            gr=lambda p:np.stack([g.ev(p+d)-g.ev(p-d) for d in np.eye(3)*e],-1)
            nn=gr(v2);nn/=np.maximum(ln(nn),1e-9)[:,None]
            fn=np.cross(v2[f2[:,1]]-v2[f2[:,0]],v2[f2[:,2]]-v2[f2[:,0]]); 
            if (fn*nn[f2[:,0]]).sum()<0: f2=f2[:,::-1]
            ao=np.ones(len(v2))
            for s,w in((.04,.35),(.12,.35),(.3,.3)): ao-=w*np.clip(1-full(v2+nn*s)/s,0,1)
            ds=np.stack([q[0](v2) for q in g.p],-1);b=ds.argmin(-1)
            col=np.array([[*q[1],q[2]] for q in g.p],float)[b]
            P.append(v2);F.append(f2+o);N.append(nn);C.append(col);A.append(np.clip(ao,.12,1));o+=len(v2)
        res_.append((np.concatenate(P).astype(np.float32),np.concatenate(F).astype(np.uint16 if o<65536 else np.uint32),np.concatenate(N),np.concatenate(C),np.concatenate(A)))
    print(name,[(len(r[0]),len(r[1])) for r in res_],flush=True);return name,res_
def save(models,path):
    J={};b=b''
    for name,L in models:
        J[name]=[]
        for p,f,n,c,a in L:
            J[name].append([len(p),f.size,len(b)])
            b+=p.tobytes()+np.c_[np.round(n*127),np.round(a*127)].astype(np.int8).tobytes()+c.clip(0,255).astype(np.uint8).tobytes()+f.astype(np.uint16).tobytes()
            b+=b'\0'*(-len(b)%4)
    j=json.dumps(J).encode();j+=b' '*(-len(j)%4);open(path,'wb').write(__import__('gzip').compress(struct.pack('<I',len(j))+j+b,9));print(path,len(b)/1e6)
