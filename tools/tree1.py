# scan -> clusters, card list, tile subsets, trunk source
import sys;sys.path.insert(0,'tools')
from gl import *
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree
name,short,K,sc=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]);rng=np.random.default_rng(3)
L=load(name);by={('leaves' if 'leaves' in p['mat'] else 'twig' if 'branches' in p['mat'] else 'trunk'):p for p in L}
base=by['trunk']['P'];lo=base[base[:,1]<base[:,1].min()+.02*np.ptp(base[:,1])];org=np.array([lo[:,0].mean(),by['trunk']['P'][:,1].min()+.02,lo[:,2].mean()])
for p in by.values(): p['P']=((p['P']-org)*sc).astype(np.float32)
def cen(p):
    k,l=comps(p);n=np.bincount(l,minlength=k)[:,None];c=np.stack([np.bincount(l,p['P'][:,i],k) for i in range(3)],1)/n;mn=np.full((k,3),1e9);mx=-mn;np.minimum.at(mn,l,p['P']);np.maximum.at(mx,l,p['P']);return l,c,np.linalg.norm(mx-mn,axis=1)
ll,lc,_=cen(by['leaves']);bl,bc,bs=cen(by['twig']);print(name,'leaves',len(lc),'twigs',len(bc),bs.min(),np.median(bs),bs.max())
C,a=kmeans2(lc[rng.permutation(len(lc))[:30000]],K,minit='++',seed=2,iter=25);T=cKDTree(C);_,a=T.query(lc);n=np.bincount(a,minlength=K);ok=n>len(lc)/K*.15
r=np.array([np.sqrt(((lc[a==i]-C[i])**2).sum(1).mean()) if n[i] else 0 for i in range(K)]);print('clusters',ok.sum(),'r',np.median(r))
ctr=lc.mean(0);ext=np.abs(lc-ctr);ex=np.percentile(ext,97,0)
med=np.median(r);sel=[i for i in np.argsort(np.abs(r-med)) if ok[i] and n[i]>np.median(n)][:4]
def write(fn,parts,**m):
    P=[];N=[];U=[];A=[];M=[];F=[];o=0
    for p,vm,fm,mt in parts:
        idx=-np.ones(len(p['P']),np.int64);w=np.flatnonzero(vm);idx[w]=np.arange(len(w))+o;o+=len(w);P.append(p['P'][w]);N.append(p['N'][w]);U.append(p['UV'][w]);q=(p['P'][w]-m['c'])/m['e'];A.append(np.linalg.norm(q,axis=1));M.append(np.full(len(w),mt));F.append(idx[p['F'][fm]])
    P=np.concatenate(P).astype(np.float32);d=dict(nv=len(P),nf=int(sum(map(len,F))),c=list(map(float,m['c'])),dir=list(map(float,m['dir'])),h=float(m['h']))
    with open(f'work/tr/{fn}.bin','wb') as f:
        f.write(P.tobytes());f.write(np.concatenate(N).astype(np.float32).tobytes());f.write(np.concatenate(U).astype(np.float32).tobytes());f.write(np.concatenate(A).astype(np.float32).tobytes());f.write(np.concatenate(M).astype(np.float32).tobytes());f.write(np.concatenate(F).astype(np.uint32).tobytes())
    json.dump(d,open(f'work/tr/{fn}.json','w'));print(fn,d)
_,ba=T.query(bc);tiles=[]
for j,i in enumerate(sel):
    vl=(a==i)[ll];vb=((ba==i)&(bs<med*4))[bl];d=C[i]-ctr;d[1]=0;d/=np.linalg.norm(d)+1e-6;h=np.abs(by["leaves"]["P"][vl]-C[i]).max()*1.02;tiles.append(h/r[i])
    write(f'{short}_c{j}',[(by['leaves'],vl,vl[by['leaves']['F'][:,0]],1),(by['twig'],vb,vb[by['twig']['F'][:,0]],0)],c=C[i],e=np.full(3,h),dir=d,h=h)
allP=by['leaves']['P'];h=max(np.abs(allP[:,[0,2]]).max(),np.percentile(allP[:,1],100)/2)*1.02;hh=allP[:,1].max()*1.02/2
for j,an in enumerate((.3,.3+np.pi/2)):
    big=(bs>np.percentile(bs,40))[bl];t=by['trunk'];one=np.ones(len(t['P']),bool);al=np.ones(len(allP),bool);w={}
    write(f'{short}_i{j}',[(by['leaves'],al,al[by['leaves']['F'][:,0]],1),(by['twig'],big,big[by['twig']['F'][:,0]],0),(t,one,one[t['F'][:,0]],2)],c=np.array([0,hh,0]),e=np.array([ex[0],hh,ex[2]])*1.0,dir=[np.cos(an),0,np.sin(an)],h=max(h,hh))
cards=[]
for i in range(K):
    if not ok[i]: continue
    d=C[i]-ctr;cn=d/ex;cards.append([*map(float,C[i]),*map(float,cn),float(r[i]*np.mean(tiles)),int(rng.integers(4))])
# trunk + thick twigs
order=np.argsort(-bs)[:int(sys.argv[5])];keep=np.isin(bl,order);t=by['trunk'];b=by['twig'];ix=np.cumsum(keep)-1
for nm,P,N,U,F in(('trunk',t['P'],t['N'],t['UV'],t['F']),('bough',b['P'][keep],b['N'][keep],b['UV'][keep],ix[b['F'][keep[b['F'][:,0]]]])):
    with open(f'work/tr/{short}_{nm}.bin','wb') as f: f.write(P.astype(np.float32).tobytes());f.write(N.astype(np.float32).tobytes());f.write(U.astype(np.float32).tobytes());f.write(F.astype(np.uint32).tobytes())
    json.dump(dict(nv=len(P),nf=len(F)),open(f'work/tr/{short}_{nm}.json','w'));print(nm,len(P),len(F))
json.dump(dict(cards=cards,h=float(max(h,hh)),hh=float(hh),ctr=ctr.tolist(),ex=ex.tolist()),open(f'work/tr/{short}.json','w'));print('h',h,hh,ex,ctr)
