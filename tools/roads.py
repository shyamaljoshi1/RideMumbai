from common import *
import pyarrow.parquet as pq, shapely, time, pickle, heapq, collections
from shapely.ops import substring
t0=time.time()
CL={'motorway':0,'trunk':1,'primary':2,'secondary':3,'tertiary':4,'residential':5,'unclassified':5,'living_street':6,'service':7,'unknown':7,'pedestrian':8,'cycleway':8,'path':9,'track':9,'rail':20,'metro':21}
WD={0:12,1:11,2:9.5,3:8,4:7,5:5.2,6:4,7:3.6,8:4,9:2.2,20:3.4,21:9}
rows=pq.read_table('data/segment.parquet',columns=['names','subtype','class','road_flags','rail_flags','width_rules','level_rules','connectors','access_restrictions','geometry']).to_pylist()
print('read',time.time()-t0,flush=True)
use=collections.Counter(); S=[]
for r in rows:
    if r['subtype']=='rail': k={'standard_gauge':20,'subway':21,'monorail':21}.get(r['class'])
    elif r['subtype']=='road': k=CL.get(r['class'])
    else: k=None
    if k is None: continue
    if k==9 and False: continue
    cs=sorted({(round(c['at'],6),c['connector_id']) for c in (r['connectors'] or [])})
    S.append((k,cs,r))
    for at,c in cs: use[c]+= (1 if at<1e-5 or at>1-1e-5 else 2)
ids={}; nid=lambda c: ids.setdefault(c,len(ids))
E=[]; 
for si,(k,cs,r) in enumerate(S):
    xy=proj(shapely.get_coordinates(shapely.from_wkb(r['geometry']))); seg=np.hypot(*np.diff(xy,axis=0).T); keep=np.r_[True,seg>1e-3]; xy=xy[keep]
    if len(xy)<2: continue
    L=shapely.linestrings(xy); ln=L.length
    if ln<2: continue
    cuts={0.0:None,1.0:None}
    for at,c in cs:
        if at<1e-5: cuts[0.0]=c
        elif at>1-1e-5: cuts[1.0]=c
        elif use[c]>=3 : cuts[at]=c
    lv=[]
    for q in r['level_rules'] or []:
        a,b=q['between'] or [0,1]; lv.append((a or 0,b if b is not None else 1,q['value']))
        for z in(a,b):
            if z and 0<z<1 and min(abs(z-x) for x in cuts)*ln>1.5: cuts[z]=None
    # subdivide long
    ks=sorted(cuts); 
    for a,b in list(zip(ks,ks[1:])):
        n=int((b-a)*ln//380)
        for j in range(1,n+1): cuts[a+(b-a)*j/(n+1)]=None
    ks=sorted(cuts); nm=(r['names'] or {}).get('primary') or ''; en=dict((r['names'] or {}).get('common') or []).get('en'); nm=en or nm
    one=any(x['access_type']=='denied' and (x['when'] or {}).get('heading')=='backward' and not (x['when'] or {}).get('mode') for x in (r['access_restrictions'] or []))
    wr=[x['value'] for x in (r['width_rules'] or []) if x['value']]; w=WD[k]
    if k<20 and wr: w=min(max(wr[0],2.4),22)
    elif k in(0,1,2,3) and not one: w*=1.45 if k<3 else 1.3
    N=[nid(cuts[x]) if cuts[x] else nid((si,round(x,6))) for x in ks]
    for a,b,na,nb in zip(ks,ks[1:],N,N[1:]):
        m=(a+b)/2; l=max([v for p,q,v in lv if p<=m<=q],key=abs,default=0)
        g=substring(L,a,b,normalized=True)
        if g.geom_type!='LineString' or g.length<.8: 
            continue
        g=shapely.simplify(g,.25); E.append([k,w,one,l,nm,na,nb,g])
print('edges',len(E),'nodes',len(ids),time.time()-t0,flush=True)
E=[e for e in E if e[3]>=0]
K=np.array([e[0] for e in E]); G=np.array([e[7] for e in E],dtype=object); LV=np.array([e[3] for e in E]); LEN=shapely.length(G)
# clearance to buildings
B=pickle.load(open('work/bld.pkl','rb')); tr=shapely.STRtree(B['g'])
cl=np.full(len(E),99.)
q=np.nonzero((K<20)&(LV==0))[0]; mn=np.full((3,len(q)),20.)
for j,f in enumerate((.25,.5,.75)):
    pt=shapely.line_interpolate_point(G[q],f,normalized=True)
    (i,_),d=tr.query_nearest(pt,max_distance=20,return_distance=True,all_matches=False); mn[j][i]=d
cl[q]=np.sort(mn,0)[1]
W=np.array([e[1] for e in E],float); lowc=(K>=3)&(K<20)
W=np.where(lowc,np.clip(np.minimum(W,2*cl-.3),2.2,None),W); W=np.where((K<3),np.clip(np.minimum(W,2*cl-.3),W*.7,None),W)
SW=np.where((K<=6)&(K>0)&(LV==0),np.minimum(np.where(K<=3,2.8,np.where(K==4,2.2,1.5)),cl-W/2-.2),0); SW[SW<.8]=0; SW[(K==0)]=0
print('clear',time.time()-t0,flush=True)
# node info
n=len(ids); deg=np.zeros(n,int); mw=np.zeros(n)
for e,k,w in zip(E,K,W):
    if k<20:
        for v in e[5:7]: deg[v]+=1; mw[v]=max(mw[v],w)
two=collections.defaultdict(list)
for i,(e,k,w) in enumerate(zip(E,K,W)):
    if k<9:
        for v in e[5:7]: two[v].append((w,i))
trim=lambda v,i: max([w for w,j in two[v] if j!=i],default=0)/2 if deg[v]>=3 else 0
# elevated heights: distance from ground nodes across level>=1 subgraph
el=np.nonzero(LV>0)[0]; adj=collections.defaultdict(list); gnd=set(); tgt=collections.defaultdict(float)
for i in el: e=E[i]; adj[e[5]].append((e[6],LEN[i])); adj[e[6]].append((e[5],LEN[i]))
for i in np.nonzero(LV==0)[0]: gnd.add(E[i][5]); gnd.add(E[i][6])
D={v:0. for v in adj if v in gnd}; pqh=[(0.,v) for v in D]; heapq.heapify(pqh)
while pqh:
    d,v=heapq.heappop(pqh)
    if d>D[v]: continue
    for u,l in adj[v]:
        if d+l<D.get(u,1e9): D[u]=d+l; heapq.heappush(pqh,(d+l,u))
sdf=np.load('work/sdf.npy',mmap_mode='r')
def sea(p):
    j=np.clip(((p[:,0]-X0)/4).astype(int),0,sdf.shape[1]-1); i=np.clip(((p[:,1]-Z0)/4).astype(int),0,sdf.shape[0]-1); return sdf[i,j]
HT={}
hw={v:0. for v in adj}
for i in el:
    e=E[i]; p=shapely.get_coordinates(e[7]); T={20:6.5,21:10.}.get(e[0],6.2)*(1 if e[3]==1 else 1+.75*(min(e[3],4)-1)); 
    if (sea(p)<-45).mean()>.5: T=max(T,17 if e[0]<20 else 12)
    e.append(T)
    for v in e[5:7]: hw[v]=max(hw[v],T)
for i in el:   # dense resample with profile
    e=E[i]; L=LEN[i]; m=max(1,int(L//18)); s=np.unique(np.r_[np.linspace(0,L,m+1),shapely.line_locate_point(e[7],shapely.points(shapely.get_coordinates(e[7])))]); s=s[np.r_[True,np.diff(s)>.4]]; s[-1]=L
    p=shapely.get_coordinates(shapely.line_interpolate_point(e[7],s)); da,db=D.get(e[5],1e6),D.get(e[6],1e6); d=np.minimum(da+s,db+L-s)
    t=s/L; T=np.minimum(hw[e[5]]*(1-t)+hw[e[6]]*t,1e3); sl=.075 if e[0]<20 else .035
    x=np.clip(d*sl/np.maximum(T,1),0,1.6); h=T*np.where(x<1.5,1-np.maximum(0,1-x/1.5)**1.5,1); HT[i]=(p,h)
print('elev',len(el),'max',max(h.max() for p,h in HT.values()),time.time()-t0,flush=True)
out=[]
for i,e in enumerate(E):
    k=e[0]; p=HT[i][0] if i in HT else shapely.get_coordinates(e[7]); h=HT[i][1] if i in HT else None
    a,b=e[5],e[6]; ta,tb=trim(a,i),trim(b,i)
    fl=(1 if e[2] else 0)|(2 if deg[a]>=3 else 0)|(4 if deg[b]>=3 else 0)|(8 if h is not None else 0)|(16 if deg[a]==1 else 0)|(32 if deg[b]==1 else 0)
    out.append((k,W[i],SW[i],fl,e[4],a,b,ta,tb,p.astype(np.float32),h))
pickle.dump(out,open('work/roads.pkl','wb'),4)
print(collections.Counter(K.tolist()),'km',LEN[K<20].sum()/1000,time.time()-t0)
