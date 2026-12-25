from common import *
import sys, pickle, shapely, gzip, json, struct, time, os, collections, pyarrow.parquet as pq, mapbox_earcut as ec
from scipy import ndimage as nd
from skimage import measure
import multiprocessing as mp
t0=time.time()
B=pickle.load(open('work/bld.pkl','rb')); R=pickle.load(open('work/roads.pkl','rb')); E=np.load('work/elev.npy')
# platforms as buildings
inf=pq.read_table('data/infra.parquet').to_pylist(); g8=[]; pts=collections.defaultdict(list); st=[]
cellof=lambda x,z:(int((z-Z0)//C)*NX+int((x-X0)//C)) if X0<=x<X0+NX*C and Z0<=z<Z0+NZ*C else -1
for r in inf:
    g=shapely.transform(shapely.from_wkb(r['geometry']),proj); c=r['class']
    if c=='platform' and g.geom_type=='Polygon' and g.area>60: g8.append(shapely.Polygon(shapely.simplify(g,.3).exterior))
    k={'bus_stop':2,'traffic_signals':3,'power_tower':4,'street_lamp':5}.get(c)
    if k: q=g.centroid; pts[cellof(q.x,q.y)].append((k,q.x,q.y))
    if c in('railway_station','subway_station'):
        q=g.centroid; n=r['names'] or {}; co=dict(n.get('common') or []); 
        if n.get('primary'): st.append([co.get('en') or n['primary'],co.get('mr') or co.get('hi') or '',round(q.x),round(q.y),1 if c[0]=='s' else 0])
for r in pq.read_table('data/land.parquet').to_pylist():
    if r['class']=='tree': q=shapely.transform(shapely.from_wkb(r['geometry']),proj).centroid; pts[cellof(q.x,q.y)].append((1,q.x,q.y))
g=np.concatenate([B['g'],np.array(g8,dtype=object)]); H=np.r_[B['h'],np.full(len(g8),1.0)]; ST=np.r_[B['st'],np.full(len(g8),8)].astype(np.uint8); 
cen=shapely.centroid(g); cx,cz=shapely.get_x(cen),shapely.get_y(cen)
g=shapely.normalize(g)
co,ix=shapely.get_coordinates(g,return_index=True); nv=np.bincount(ix,minlength=len(g)); 
last=np.r_[ix[1:]!=ix[:-1],True]; P=co[~last]; I=ix[~last]; nv-=1; off=np.r_[0,np.cumsum(nv)]
nxt=np.arange(len(P))+1; nxt[off[1:]-1]=off[:-1]; mid=(P+P[nxt])/2; wl=np.hypot(*(P-P[nxt]).T)
# shopfront walls
maj=[(shapely.linestrings(r[9]),r[1]/2+r[2]) for r in R if r[0] in(1,2,3,4) and r[10] is None and len(r[9])>1]; mg=np.array([m[0] for m in maj],dtype=object); mo=np.array([m[1] for m in maj]); T=shapely.STRtree(mg)
cand=np.nonzero((wl>2.8)&(ST[I]!=8)&(ST[I]!=5))[0]; shop=np.zeros(len(P),bool)
n=(P[nxt]-P)[cand]/wl[cand,None]; 
area2=np.add.reduceat(P[:,0]*P[nxt][:,1]-P[nxt][:,0]*P[:,1],off[:-1]); sg=np.sign(area2)[I[cand]]; out=np.stack([n[:,1],-n[:,0]],1)*sg[:,None]
a=mid[cand]; ray=shapely.linestrings(np.stack([a+out*.3,a+out*9.5],1)); hit=np.unique(T.query(ray,predicate='intersects')[0]); shop[cand[hit]]=True
bt=shapely.STRtree(g); 
print('shops',shop.sum(),time.time()-t0,flush=True)
bits=np.zeros(len(g),np.uint32); k=np.arange(len(P))-off[I]; m=shop&(k<32); np.bitwise_or.at(bits,I[m],(1<<k[m].astype(np.uint64)).astype(np.uint32))
bc=((cz-Z0)//C).astype(int)*NX+((cx-X0)//C).astype(int); bo=np.argsort(bc,kind='stable'); bs=np.searchsorted(bc[bo],np.arange(NX*NZ+1))
# splat
sdf=np.load('work/sdf.npy').astype(np.float32); lc=np.load('work/lc.npy')
def samp(a,s,sm):
    a=nd.gaussian_filter(a.astype(np.float32),sm) if sm else a; n=64; z=(np.arange(NZ*n+1)*C/n)*s-.5; x=(np.arange(NX*n+1)*C/n)*s-.5
    return nd.map_coordinates(a,np.meshgrid(z,x,indexing='ij'),order=1,mode='nearest')
SD=samp(sdf,.25,0); gr=samp(np.isin(lc,[1,5,6])*np.where(lc==6,.6,1.),.125,.7); wo=samp(np.isin(lc,[2,3]),.125,.7)
dens=np.zeros(lc.shape,np.float32); np.add.at(dens,(np.clip(((cz-Z0)*.125).astype(int),0,lc.shape[0]-1),np.clip(((cx-X0)*.125).astype(int),0,lc.shape[1]-1)),np.minimum(shapely.area(g),900)/64)
ur=np.clip(np.maximum(samp(dens,.125,5)*2.2,samp(dens,.125,11)*3.2),0,1); ur=np.maximum(ur,samp(lc==7,.125,2)*.8); sa=samp(lc==4,.125,1)
SP=np.stack([np.clip(SD*3+128,0,255),np.maximum(gr*255,0),wo*255,np.clip(ur*200-sa*0,0,200)+(sa>.5)*55],-1).clip(0,255).astype(np.uint8)
landc=np.array([[ (SD[i*64:i*64+65,j*64:j*64+65]>-8).any() for j in range(NX)] for i in range(NZ)])
print('splat',time.time()-t0,flush=True)
# coast contours
seg=collections.defaultdict(list)
for c in measure.find_contours(sdf,0.):
    if len(c)<8: continue
    c=measure.approximate_polygon(c,.12); q=np.stack([X0+(c[:,1]+.5)*4,Z0+(c[:,0]+.5)*4],1)
    for p0,p1 in zip(q,q[1:]):
        L=np.hypot(*(p1-p0)); n=int(L//40)+1
        for t in range(n):
            u=p0+(p1-p0)*t/n; v=p0+(p1-p0)*(t+1)/n; k=cellof(*((u+v)/2)); 
            if k>=0: seg[k].append((*u,*v))
# lakes
def el(x,z):
    i=np.clip((np.asarray(z)-Z0)/50,0,E.shape[0]-1); j=np.clip((np.asarray(x)-X0)/50,0,E.shape[1]-1); return nd.map_coordinates(E,[np.atleast_1d(i),np.atleast_1d(j)],order=1)
lake=collections.defaultdict(list)
for r in pq.read_table('data/water.parquet').to_pylist():
    G=shapely.from_wkb(r['geometry'])
    if 'Polygon' not in G.geom_type or r['class']=='ocean': continue
    G=shapely.transform(G,proj)
    for q in (G.geoms if hasattr(G,'geoms') else [G]):
        if q.area<1500 : continue
        c=shapely.get_coordinates(q.exterior); lv=float(np.percentile(el(c[:,0],c[:,1]),10))
        if lv<4.5: continue
        lv-=.7
        q=shapely.simplify(q,1.).buffer(2.5); x0,z0,x1,z1=q.bounds
        E_i=slice(max(0,int((z0-Z0)/50)),int((z1-Z0)/50)+2); 
        zz=Z0+np.arange(E.shape[0])[E_i]*50.; J=slice(max(0,int((x0-X0)/50)),int((x1-X0)/50)+2); xx=X0+np.arange(E.shape[1])[J]*50.
        if len(zz) and len(xx):
            GX,GZ=np.meshgrid(xx,zz); M=shapely.contains_xy(q,GX,GZ); s=E[E_i,J]; s[M]=lv+.7; E[E_i,J]=s
        for i in range(max(0,int((z0-Z0)//C)),min(NZ-1,int((z1-Z0)//C))+1):
            for j in range(max(0,int((x0-X0)//C)),min(NX-1,int((x1-X0)//C))+1):
                w=shapely.intersection(q,shapely.box(X0+j*C,Z0+i*C,X0+j*C+C,Z0+i*C+C))
                for y in (w.geoms if hasattr(w,'geoms') else [w]):
                    if y.geom_type!='Polygon' or y.area<5: continue
                    rg=[np.array(y.exterior.coords)[:-1]]+[np.array(h.coords)[:-1] for h in y.interiors]; v=np.concatenate(rg); tri=ec.triangulate_float64(v,np.cumsum([len(a) for a in rg]).astype(np.uint32))
                    lake[i*NX+j].append((lv,v,tri))
np.save('work/elev2.npy',E)
rc=collections.defaultdict(list)
for k,r in enumerate(R):
    p=r[9]; q=p[len(p)//2] if len(p)>2 else (p[0]+p[-1])/2; c=cellof(*q)
    if c>=0: rc[c].append(k)
print('prep',time.time()-t0,flush=True)
q16=lambda a:np.clip(np.round(a*20),-32767,32767).astype(np.int16)
def cell(i,j):
    c=i*NX+j; ox,oz=X0+j*C,Z0+i*C; b=bo[bs[c]:bs[c+1]]; hdr=[]; bl=[]
    b=b[nv[b]<255]; 
    def add(a): a=np.ascontiguousarray(a); s=a.tobytes(); s+=b'\0'*(-len(s)%4); hdr.append(a.size); bl.append(s)
    sp=SP[i*64:i*64+65,j*64:j*64+65]; add(np.moveaxis(sp,-1,0))
    add(nv[b].astype(np.uint8)); add(ST[b]); add(np.round(H[b]*10).astype(np.uint16)); add(bits[b])
    if len(b):
        ix=np.concatenate([np.arange(off[x],off[x+1]) for x in b]); v=np.round((P[ix]-[ox,oz])*20).astype(np.int32); d=np.diff(v,axis=0,prepend=0); d=np.clip(d,-32767,32767)
        f=np.r_[0,np.cumsum(nv[b])[:-1]]; d[f]=v[f]; d=d.astype(np.int16)
    else: d=np.zeros((0,2),np.int16)
    add(d[:,0]);add(d[:,1])
    r=[R[k] for k in rc.get(c,[])]; names=[]; ni={}
    for x in r:
        if x[4] not in ni: ni[x[4]]=len(names); names.append(FIXN.get(x[4],x[4]).strip('\u202a\u202b\u202c\u200e\u200f'))
    add(np.array([x[0] for x in r],np.uint8)); add(np.array([min(255,x[1]*10) for x in r],np.uint8)); add(np.array([x[2]*10 for x in r],np.uint8)); add(np.array([x[3] for x in r],np.uint8))
    add(np.array([ni[x[4]] for x in r],np.uint16)); add(np.array([x[5] for x in r],np.uint32)); add(np.array([x[6] for x in r],np.uint32))
    add(np.array([min(255,x[7]*10) for x in r],np.uint8)); add(np.array([min(255,x[8]*10) for x in r],np.uint8)); add(np.array([len(x[9]) for x in r],np.uint16))
    pp=np.concatenate([x[9]-[ox,oz] for x in r]) if r else np.zeros((0,2)); add(q16(pp[:,0])); add(q16(pp[:,1]))
    add((np.concatenate([x[10] for x in r if x[10] is not None])*100).astype(np.uint16) if any(x[10] is not None for x in r) else np.zeros(0,np.uint16))
    s=np.array(seg.get(c,[]),float).reshape(-1,4)-[ox,oz,ox,oz]; add(q16(s))
    k=lake.get(c,[]); vo=0; lv=[];tr=[];ly=[]
    for l,v,t in k: lv.append(v-[ox,oz]); tr.append(t+vo); ly.append(np.full(len(v),l)); vo+=len(v)
    add(q16(np.concatenate(lv)) if k else np.zeros(0,np.int16)); add((np.concatenate(ly)*50).astype(np.uint16) if k else np.zeros(0,np.uint16)); add(np.concatenate(tr).astype(np.uint16) if k else np.zeros(0,np.uint16))
    p=pts.get(c,[]); add(np.array([x[0] for x in p],np.uint8)); add(q16(np.array([(x[1]-ox,x[2]-oz) for x in p]).reshape(-1,2)))
    add(np.frombuffer('\n'.join(names).encode(),np.uint8))
    return struct.pack(f'<{len(hdr)}I',*hdr)+b''.join(bl)
OUT='game/data'
def pack(a):
    pi,pj=a; cs=[]; 
    for i in range(pi*PK,min(NZ,pi*PK+PK)):
        for j in range(pj*PK,min(NX,pj*PK+PK)):
            c=i*NX+j
            if landc[i,j] or rc.get(c) or bs[c+1]>bs[c]: cs.append((i*NX+j,cell(i,j)))
    if not cs: return a,0
    h=struct.pack('<I',len(cs)); o=4+8*len(cs)
    for k,s in cs: h+=struct.pack('<II',k,o); o+=len(s)
    z=gzip.compress(h+b''.join(s for k,s in cs),9); open(f'{OUT}/p{pi}_{pj}.bin','wb').write(z); return a,len(z)
FIXN={'वि.वा. शिरवाडकर मार्ग':'V. V. Shirwadkar Marg','लाईन ७':'Line 7','डा.ॅ दादाभाई नरोजी मार्ग':'Dr. Dadabhai Naoroji Road','बेलापूर उड्डाणपूल':'Belapur Flyover','केळेवाडी':'Kelewadi','روڈ 13':'Road 13'}
if __name__=='__main__':
    for f in os.listdir(OUT): os.path.exists(f'{OUT}/{f}') and f[0]=='p' and f.endswith('.bin') and os.remove(f'{OUT}/{f}')
    L=[(i,j) for i in range(-(-NZ//PK)) for j in range(-(-NX//PK))]
    with mp.get_context('fork').Pool(4) as Po: r=Po.map(pack,L,chunksize=4)
    ok=[a for a,s in r if s]; print('packs',len(ok),'MB',sum(s for a,s in r)/1e6,'max',max(s for a,s in r)/1e6)
    # global
    big=np.nonzero((B['h']>=24))[0]; e=shapely.oriented_envelope(B['g'][big]); cc=shapely.get_coordinates(e).reshape(-1,5,2); 
    u=cc[:,1]-cc[:,0]; v=cc[:,2]-cc[:,1]; lu=np.hypot(*u.T); lv=np.hypot(*v.T); m=(cc[:,0]+cc[:,2])/2
    fa=np.stack([(m[:,0]-X0),(m[:,1]-Z0),lu*10,lv*10,(np.arctan2(u[:,1],u[:,0])%(2*np.pi))*10000,B['h'][big]*100,B['st'][big]],1).clip(0,65535).astype(np.uint16)
    print('far',len(fa)); ee=np.round(E*100).clip(0,65535).astype(np.uint16)
    open(f'{OUT}/world.bin','wb').write(gzip.compress(struct.pack('<4I',ee.shape[1],ee.shape[0],len(fa),0)+ee.tobytes()+fa.T.tobytes(),9))
    json.dump(dict(NX=NX,NZ=NZ,C=C,PK=PK,X0=X0,Z0=Z0,lon0=LON0,lat0=LAT0,mx=MX,mz=MY,packs=[f'{a}_{b}' for a,b in ok],stations=st),open(f'{OUT}/world.json','w'),ensure_ascii=False)
    print('stations',len(st),st[:3],time.time()-t0)
